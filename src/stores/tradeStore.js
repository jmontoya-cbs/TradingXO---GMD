// ═══════════════════════════════════════════════════════
// STORE - Estado global con Zustand + WebSocket centralizado
// ═══════════════════════════════════════════════════════

import { create } from 'zustand';
import { DERIV_WS_URL } from '../constants/deriv';

// ── Demo data generator ──
const generateDemoData = (count = 300) => {
    const data = [];
    let price = 1000 + Math.random() * 500;
    const baseTime = Date.now() - count * 3600000;

    for (let i = 0; i < count; i++) {
        const volatility = 2 + Math.random() * 8;
        const trend = Math.sin(i / 30) * 0.3;
        const open = price;
        const close = open + (Math.random() - 0.48 + trend * 0.1) * volatility;
        const high = Math.max(open, close) + Math.random() * volatility * 0.5;
        const low = Math.min(open, close) - Math.random() * volatility * 0.5;

        data.push({
            time: new Date(baseTime + i * 3600000).toISOString().slice(0, 16),
            open: +open.toFixed(2),
            high: +high.toFixed(2),
            low: +low.toFixed(2),
            close: +close.toFixed(2),
            volume: Math.floor(100 + Math.random() * 900),
        });

        price = close;
    }
    return data;
};

// ── Internal WebSocket state (not in Zustand to avoid re-renders) ──
let _ws = null;
let _reconnectTimer = null;
let _reconnectAttempt = 0;
let _intentionalDisconnect = false;

const MAX_RECONNECT_DELAY = 30000;

function _cleanup() {
    if (_reconnectTimer) {
        clearTimeout(_reconnectTimer);
        _reconnectTimer = null;
    }
    if (_ws) {
        _ws.onopen = null;
        _ws.onmessage = null;
        _ws.onerror = null;
        _ws.onclose = null;
        if (_ws.readyState === WebSocket.OPEN || _ws.readyState === WebSocket.CONNECTING) {
            _ws.close();
        }
        _ws = null;
    }
}

export const useTradeStore = create((set, get) => ({
    // ── Chart data ──
    data: generateDemoData(),
    dataSource: 'demo', // 'demo' | 'csv' | 'live'

    // ── Connection state (centralized) ──
    activeSymbol: 'R_100',
    activeTimeframe: 3600,
    connectionStatus: 'disconnected', // 'disconnected' | 'connecting' | 'connected'
    lastTick: null,
    wsError: null,

    // ── Overlays config ──
    overlays: {
        sma20: true,
        sma50: false,
        ema9: true,
        ema21: true,
        bb: true,
        vwap: false,
        ichimoku: false,
    },

    // ── Indicator panels ──
    panels: {
        rsi: true,
        macd: true,
        stoch: false,
        atr: false,
        williams: false,
        volume: false,
    },

    // ── UI ──
    activeTab: 'chart',

    // ════════════════════════════════════
    // ACTIONS - Data
    // ════════════════════════════════════
    setData: (data, source = 'demo') => set({ data, dataSource: source }),

    updateTick: (candle) => set((state) => {
        const newData = [...state.data];
        const last = newData[newData.length - 1];

        if (last && last.time === candle.time) {
            newData[newData.length - 1] = {
                ...last,
                high: Math.max(last.high, candle.high),
                low: Math.min(last.low, candle.low),
                close: candle.close,
            };
        } else {
            newData.push(candle);
            if (newData.length > 500) newData.shift();
        }

        return { data: newData, dataSource: 'live', lastTick: candle };
    }),

    // ════════════════════════════════════
    // ACTIONS - WebSocket Connection
    // ════════════════════════════════════
    connectToSymbol: (symbol, timeframe) => {
        const state = get();

        // Prevent duplicate connections to same symbol+timeframe
        if (
            state.connectionStatus === 'connected' &&
            state.activeSymbol === symbol &&
            state.activeTimeframe === timeframe &&
            _ws && _ws.readyState === WebSocket.OPEN
        ) {
            return;
        }

        // Clean up previous connection
        _intentionalDisconnect = false;
        _cleanup();
        _reconnectAttempt = 0;

        set({
            connectionStatus: 'connecting',
            activeSymbol: symbol,
            activeTimeframe: timeframe,
            wsError: null,
        });

        try {
            const ws = new WebSocket(DERIV_WS_URL);
            _ws = ws;

            ws.onopen = () => {
                // Verify this is still the active connection
                if (_ws !== ws) return;

                _reconnectAttempt = 0;
                set({ connectionStatus: 'connected', wsError: null });

                ws.send(JSON.stringify({
                    ticks_history: symbol,
                    count: 300,
                    end: 'latest',
                    style: 'candles',
                    granularity: timeframe,
                    subscribe: 1,
                }));
            };

            ws.onmessage = (event) => {
                if (_ws !== ws) return;

                const msg = JSON.parse(event.data);

                if (msg.error) {
                    set({ wsError: msg.error.message });
                    return;
                }

                // Historical candles
                if (msg.candles) {
                    const candles = msg.candles.map(c => ({
                        time: new Date(c.epoch * 1000).toISOString().slice(0, 16),
                        epoch: c.epoch,
                        open: +c.open,
                        high: +c.high,
                        low: +c.low,
                        close: +c.close,
                        volume: 0,
                    }));
                    set({ data: candles, dataSource: 'live' });
                }

                // Real-time OHLC update
                if (msg.ohlc) {
                    const c = msg.ohlc;
                    const candle = {
                        time: new Date(+c.open_time * 1000).toISOString().slice(0, 16),
                        epoch: +c.open_time,
                        open: +c.open,
                        high: +c.high,
                        low: +c.low,
                        close: +c.close,
                        volume: 0,
                    };
                    get().updateTick(candle);
                }
            };

            ws.onerror = () => {
                if (_ws !== ws) return;
                set({ wsError: 'WebSocket connection error', connectionStatus: 'disconnected' });
            };

            ws.onclose = () => {
                if (_ws !== ws) return;
                set({ connectionStatus: 'disconnected' });

                // Auto-reconnect unless user disconnected intentionally
                if (!_intentionalDisconnect && get().activeSymbol) {
                    _scheduleReconnect();
                }
            };
        } catch (err) {
            set({ wsError: err.message, connectionStatus: 'disconnected' });
        }
    },

    disconnect: () => {
        _intentionalDisconnect = true;
        _cleanup();
        _reconnectAttempt = 0;
        set({
            connectionStatus: 'disconnected',
            wsError: null,
            lastTick: null,
        });
    },

    changeSymbol: (symbol) => {
        set({ activeSymbol: symbol });
        const state = get();
        // If connected or was connected, reconnect with new symbol
        if (state.connectionStatus === 'connected' || state.connectionStatus === 'connecting') {
            get().connectToSymbol(symbol, state.activeTimeframe);
        }
    },

    changeTimeframe: (tf) => {
        set({ activeTimeframe: tf });
        const state = get();
        if (state.connectionStatus === 'connected' || state.connectionStatus === 'connecting') {
            get().connectToSymbol(state.activeSymbol, tf);
        }
    },

    // ════════════════════════════════════
    // ACTIONS - UI & Config
    // ════════════════════════════════════
    toggleOverlay: (key) => set((state) => ({
        overlays: { ...state.overlays, [key]: !state.overlays[key] }
    })),

    togglePanel: (key) => set((state) => ({
        panels: { ...state.panels, [key]: !state.panels[key] }
    })),

    setActiveTab: (tab) => set({ activeTab: tab }),

    resetDemo: () => {
        // Disconnect if live, then load demo data
        const state = get();
        if (state.connectionStatus !== 'disconnected') {
            get().disconnect();
        }
        set({ data: generateDemoData(), dataSource: 'demo' });
    },

    loadCSV: (csvData) => {
        const state = get();
        if (state.connectionStatus !== 'disconnected') {
            get().disconnect();
        }
        set({ data: csvData, dataSource: 'csv' });
    },
}));

// ── Auto-reconnect with exponential backoff ──
function _scheduleReconnect() {
    const delay = Math.min(1000 * Math.pow(2, _reconnectAttempt), MAX_RECONNECT_DELAY);
    _reconnectAttempt++;

    _reconnectTimer = setTimeout(() => {
        const state = useTradeStore.getState();
        if (state.activeSymbol && !_intentionalDisconnect) {
            state.connectToSymbol(state.activeSymbol, state.activeTimeframe);
        }
    }, delay);
}
