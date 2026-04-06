// ═══════════════════════════════════════════════════════
// APP PRINCIPAL - Trading Analyzer v2
// ═══════════════════════════════════════════════════════

import React, { useState } from 'react';
import Chart from './components/Chart';
import { useTradeStore } from './stores/tradeStore';
import { DERIV_SYMBOLS, TIMEFRAMES, getSymbolLabel, getTimeframeLabel } from './constants/deriv';
import { generateSignals, detectCandlePatterns } from './utils/signals';
import Papa from 'papaparse';
import './App.css';

// ── Barra de Estado Persistente (siempre visible) ──
function StatusBar() {
    const {
        activeSymbol, activeTimeframe, connectionStatus,
        lastTick, dataSource, data, wsError
    } = useTradeStore();

    const statusColor = connectionStatus === 'connected' ? 'var(--green)'
        : connectionStatus === 'connecting' ? 'var(--yellow)' : 'var(--border-light)';

    const statusText = connectionStatus === 'connected'
        ? `Connected to ${getSymbolLabel(activeSymbol)}`
        : connectionStatus === 'connecting'
            ? `Connecting to ${getSymbolLabel(activeSymbol)}...`
            : dataSource === 'csv' ? 'CSV Data Loaded'
                : dataSource === 'demo' ? 'Demo Data' : 'Disconnected';

    const lastPrice = lastTick ? lastTick.close.toFixed(2)
        : data.length > 0 ? data[data.length - 1].close.toFixed(2) : '--';

    return (
        <div className="status-bar">
            <div className="status-bar-left">
                <span className="status-bar-dot" style={{ background: statusColor }} />
                <span className="status-bar-text">{statusText}</span>
                {connectionStatus === 'connected' && (
                    <span className="status-bar-tf">{getTimeframeLabel(activeTimeframe)}</span>
                )}
            </div>
            <div className="status-bar-right">
                {wsError && <span className="status-bar-error">{wsError}</span>}
                <span className="status-bar-price">{lastPrice}</span>
                <span className="status-bar-candles">{data.length} candles</span>
                <span className={`status-bar-source ${dataSource}`}>{dataSource.toUpperCase()}</span>
            </div>
        </div>
    );
}

// ── Barra de Overlays e Indicadores ──
function ControlBar() {
    const { overlays, panels, toggleOverlay, togglePanel } = useTradeStore();

    const overlayItems = [
        ['sma20', 'SMA 20', '#f0883e'],
        ['sma50', 'SMA 50', '#a371f7'],
        ['ema9', 'EMA 9', '#3fb950'],
        ['ema21', 'EMA 21', '#f778ba'],
        ['bb', 'Bollinger', '#58a6ff'],
        ['vwap', 'VWAP', '#d2a8ff'],
    ];

    const panelItems = [
        ['rsi', 'RSI'],
        ['macd', 'MACD'],
        ['stoch', 'Stochastic'],
        ['atr', 'ATR'],
        ['volume', 'Volume'],
    ];

    return (
        <div className="control-bar">
            <div className="control-group">
                <span className="control-label">Overlays:</span>
                {overlayItems.map(([key, label, color]) => (
                    <button
                        key={key}
                        className={`chip ${overlays[key] ? 'active' : ''}`}
                        style={overlays[key] ? { borderColor: color, background: color + '22', color } : {}}
                        onClick={() => toggleOverlay(key)}
                    >
                        {label}
                    </button>
                ))}
            </div>
            <div className="control-group">
                <span className="control-label">Panels:</span>
                {panelItems.map(([key, label]) => (
                    <button
                        key={key}
                        className={`chip ${panels[key] ? 'active' : ''}`}
                        onClick={() => togglePanel(key)}
                    >
                        {label}
                    </button>
                ))}
            </div>
        </div>
    );
}

// ── Panel de Senales ──
function SignalsPanel() {
    const data = useTradeStore(s => s.data);
    const activeSymbol = useTradeStore(s => s.activeSymbol);
    const connectionStatus = useTradeStore(s => s.connectionStatus);
    const activeTimeframe = useTradeStore(s => s.activeTimeframe);
    const dataSource = useTradeStore(s => s.dataSource);
    const signals = generateSignals(data);
    const patterns = detectCandlePatterns(data);

    const sigColor = signals.overall.includes('BUY') ? '#3fb950'
        : signals.overall.includes('SELL') ? '#f85149' : '#d29922';

    const sigEmoji = signals.overall.includes('BUY') ? '🟢'
        : signals.overall.includes('SELL') ? '🔴' : '🟡';

    const badgeClass = (sig) =>
        sig === 'BUY' ? 'badge-buy' : sig === 'SELL' ? 'badge-sell' : 'badge-neutral';

    return (
        <div className="card signals-panel">
            {/* Active symbol info */}
            <div className="signal-context">
                <span className="signal-context-symbol">{getSymbolLabel(activeSymbol)}</span>
                <span className="signal-context-tf">{getTimeframeLabel(activeTimeframe)}</span>
                <span className={`signal-context-source ${dataSource}`}>{dataSource.toUpperCase()}</span>
                {connectionStatus === 'connected' && <span className="signal-context-live">LIVE</span>}
            </div>

            <div className="signal-hero">
                <span className="signal-emoji">{sigEmoji}</span>
                <div>
                    <div className="signal-overall" style={{ color: sigColor }}>{signals.overall}</div>
                    <div className="signal-score">Confluence: {signals.score.toFixed(1)}%</div>
                </div>
                <div className="signal-bar-wrap">
                    <div className="signal-bar" style={{ width: `${Math.abs(signals.score)}%`, background: sigColor }} />
                </div>
            </div>

            <table className="signal-table">
                <thead>
                    <tr>
                        <th>Indicator</th>
                        <th>Signal</th>
                        <th>Detail</th>
                        <th>Weight</th>
                    </tr>
                </thead>
                <tbody>
                    {signals.signals.map((s, i) => (
                        <tr key={i}>
                            <td className="font-semibold">{s.name}</td>
                            <td><span className={`badge ${badgeClass(s.signal)}`}>{s.signal}</span></td>
                            <td className="text-muted">{s.detail}</td>
                            <td className="text-muted">{s.weight > 0 ? '+' : ''}{s.weight}</td>
                        </tr>
                    ))}
                </tbody>
            </table>

            {patterns.length > 0 && (
                <div className="patterns-section">
                    <h4>Candle Patterns Detected</h4>
                    {patterns.map((p, i) => (
                        <div key={i} className="pattern-item">
                            <span className={`badge ${badgeClass(p.type)}`}>{p.type}</span>
                            <strong>{p.name}</strong> — {p.detail}
                        </div>
                    ))}
                </div>
            )}

            {signals.pivots && (
                <div className="pivots-section">
                    <h4>Pivot Points</h4>
                    <div className="pivot-grid">
                        <div className="pivot-item sell">R3: {signals.pivots.r3.toFixed(4)}</div>
                        <div className="pivot-item sell">R2: {signals.pivots.r2.toFixed(4)}</div>
                        <div className="pivot-item sell">R1: {signals.pivots.r1.toFixed(4)}</div>
                        <div className="pivot-item neutral">Pivot: {signals.pivots.pivot.toFixed(4)}</div>
                        <div className="pivot-item buy">S1: {signals.pivots.s1.toFixed(4)}</div>
                        <div className="pivot-item buy">S2: {signals.pivots.s2.toFixed(4)}</div>
                        <div className="pivot-item buy">S3: {signals.pivots.s3.toFixed(4)}</div>
                    </div>
                </div>
            )}

            <div className="disclaimer">
                <strong>Disclaimer:</strong> This tool is for educational and informational purposes only.
                Signals are based on technical analysis and do NOT guarantee results.
                Always manage your risk and never invest more than you can afford to lose.
            </div>
        </div>
    );
}

// ── Panel de Datos / Conexion ──
function DataPanel() {
    const {
        activeSymbol, activeTimeframe, connectionStatus, wsError,
        data, dataSource,
        connectToSymbol, disconnect, changeSymbol, changeTimeframe,
        loadCSV, resetDemo
    } = useTradeStore();

    const handleCSV = (e) => {
        const file = e.target.files[0];
        if (!file) return;

        Papa.parse(file, {
            header: true,
            dynamicTyping: true,
            skipEmptyLines: true,
            complete: (results) => {
                const rows = results.data.map(r => {
                    const time = r.time || r.Time || r.date || r.Date || r.timestamp || '';
                    const open = r.open || r.Open || r.o || 0;
                    const high = r.high || r.High || r.h || 0;
                    const low = r.low || r.Low || r.l || 0;
                    const close = r.close || r.Close || r.c || 0;
                    const volume = r.volume || r.Volume || r.vol || 0;
                    return { time, open: +open, high: +high, low: +low, close: +close, volume: +volume };
                }).filter(r => !isNaN(r.close) && r.close > 0);

                if (rows.length > 10) loadCSV(rows);
                else alert('CSV needs at least 10 valid rows with columns: time, open, high, low, close');
            }
        });
    };

    const isConnected = connectionStatus === 'connected';
    const isConnecting = connectionStatus === 'connecting';

    return (
        <div className="card data-panel">
            <section>
                <h3>CSV Data</h3>
                <p className="text-muted">
                    Required columns: <code>time, open, high, low, close</code> (volume is optional)
                </p>
                <input type="file" accept=".csv" onChange={handleCSV} />
            </section>

            <hr className="divider" />

            <section>
                <h3>Connect to Deriv (Real-Time)</h3>
                <div className="connect-controls">
                    <select
                        value={activeSymbol}
                        onChange={e => changeSymbol(e.target.value)}
                        className="select-input"
                    >
                        {Object.entries(DERIV_SYMBOLS).map(([group, symbols]) => (
                            <optgroup key={group} label={group}>
                                {symbols.map(s => (
                                    <option key={s.value} value={s.value}>{s.label}</option>
                                ))}
                            </optgroup>
                        ))}
                    </select>

                    <select
                        value={activeTimeframe}
                        onChange={e => changeTimeframe(+e.target.value)}
                        className="select-input"
                    >
                        {TIMEFRAMES.map(tf => (
                            <option key={tf.value} value={tf.value}>{tf.label}</option>
                        ))}
                    </select>

                    <button
                        className={`btn ${isConnected || isConnecting ? 'btn-danger' : 'btn-primary'}`}
                        onClick={() => isConnected || isConnecting
                            ? disconnect()
                            : connectToSymbol(activeSymbol, activeTimeframe)
                        }
                    >
                        {isConnecting ? '⏳ Connecting...'
                            : isConnected ? '⏹ Disconnect' : '▶ Connect'}
                    </button>
                </div>

                {wsError && <div className="error-msg">{wsError}</div>}

                <div className={`status ${isConnected ? 'status-on' : isConnecting ? 'status-connecting' : 'status-off'}`}>
                    <span className="status-dot" />
                    {isConnected
                        ? `Receiving data from ${getSymbolLabel(activeSymbol)}...`
                        : isConnecting
                            ? `Connecting to ${getSymbolLabel(activeSymbol)}...`
                            : 'Disconnected'}
                </div>
            </section>

            <hr className="divider" />

            <section>
                <h3>Demo Data</h3>
                <button className="btn btn-secondary" onClick={resetDemo}>
                    Generate random demo data
                </button>
                <span className="text-muted" style={{ marginLeft: 12 }}>
                    Current: {dataSource.toUpperCase()} - {data.length} candles
                </span>
            </section>
        </div>
    );
}

// ── App Principal ──
export default function App() {
    const { activeTab, setActiveTab, data } = useTradeStore();
    const signals = generateSignals(data);

    const sigColor = signals.overall.includes('BUY') ? '#3fb950'
        : signals.overall.includes('SELL') ? '#f85149' : '#d29922';

    return (
        <div className="app">
            <header className="header">
                <h1 className="logo">Trading Analyzer</h1>
                <nav className="tabs">
                    {[
                        ['chart', 'Chart'],
                        ['signals', 'Signals'],
                        ['data', 'Data'],
                    ].map(([key, label]) => (
                        <button
                            key={key}
                            className={`tab ${activeTab === key ? 'active' : ''}`}
                            onClick={() => setActiveTab(key)}
                        >
                            {label}
                        </button>
                    ))}
                </nav>
            </header>

            {/* Persistent status bar - always visible */}
            <StatusBar />

            <main className="main">
                {activeTab === 'chart' && (
                    <>
                        <ControlBar />
                        <Chart />
                        <div className="signal-summary">
                            <span className="signal-summary-label" style={{ color: sigColor }}>
                                {signals.overall.includes('BUY') ? '🟢' : signals.overall.includes('SELL') ? '🔴' : '🟡'}
                                {' '}{signals.overall}
                            </span>
                            <span className="text-muted">Confluence: {signals.score.toFixed(0)}%</span>
                            <div className="signal-bar-wrap small">
                                <div className="signal-bar" style={{ width: `${Math.abs(signals.score)}%`, background: sigColor }} />
                            </div>
                        </div>
                    </>
                )}
                {activeTab === 'signals' && <SignalsPanel />}
                {activeTab === 'data' && <DataPanel />}
            </main>
        </div>
    );
}
