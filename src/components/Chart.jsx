// ═══════════════════════════════════════════════════════
// CHART - Grafico profesional con Lightweight Charts v5
// ═══════════════════════════════════════════════════════

import { useEffect, useRef, useMemo } from 'react';
import {
    createChart,
    CandlestickSeries,
    LineSeries,
    HistogramSeries,
} from 'lightweight-charts';
import { useTradeStore } from '../stores/tradeStore';
import {
    calcSMA, calcEMA, calcBollingerBands, calcRSI,
    calcMACD, calcStochastic, calcATR, calcVWAP
} from '../utils/indicators';

const COLORS = {
    bg: '#0d1117',
    text: '#8b949e',
    grid: '#161b22',
    up: '#3fb950',
    down: '#f85149',
    sma20: '#f0883e',
    sma50: '#a371f7',
    ema9: '#3fb950',
    ema21: '#f778ba',
    bbUpper: '#58a6ff',
    bbMiddle: '#58a6ff',
    bbLower: '#58a6ff',
    vwap: '#d2a8ff',
};

const PANEL_HEIGHT = 150;

function createSubChart(container, height = PANEL_HEIGHT) {
    return createChart(container, {
        width: container.clientWidth,
        height,
        layout: {
            background: { color: COLORS.bg },
            textColor: COLORS.text,
            fontSize: 11,
        },
        grid: {
            vertLines: { color: COLORS.grid },
            horzLines: { color: COLORS.grid },
        },
        crosshair: {
            mode: 0,
            vertLine: { color: '#484f58', style: 2, width: 1 },
            horzLine: { color: '#484f58', style: 2, width: 1 },
        },
        rightPriceScale: {
            borderColor: '#21262d',
            scaleMargins: { top: 0.1, bottom: 0.1 },
        },
        timeScale: {
            borderColor: '#21262d',
            timeVisible: true,
            secondsVisible: false,
            visible: false,
        },
    });
}

// Helper: convert indicator array to line data
const toLineData = (values, chartData) =>
    values.map((v, i) => v !== null && chartData[i] ? { time: chartData[i].time, value: v } : null)
        .filter(d => d !== null);

export default function Chart() {
    const mainChartRef = useRef(null);
    const mainContainerRef = useRef(null);
    const seriesRef = useRef({});
    const { data, overlays, panels } = useTradeStore();

    const chartData = useMemo(() => {
        return data.map((d) => ({
            time: Math.floor(new Date(d.time).getTime() / 1000),
            open: d.open,
            high: d.high,
            low: d.low,
            close: d.close,
        }));
    }, [data]);

    // Initialize main chart
    useEffect(() => {
        if (!mainContainerRef.current) return;

        const chart = createChart(mainContainerRef.current, {
            width: mainContainerRef.current.clientWidth,
            height: 450,
            layout: {
                background: { color: COLORS.bg },
                textColor: COLORS.text,
                fontSize: 12,
            },
            grid: {
                vertLines: { color: COLORS.grid },
                horzLines: { color: COLORS.grid },
            },
            crosshair: {
                mode: 0,
                vertLine: { color: '#484f58', style: 2, width: 1 },
                horzLine: { color: '#484f58', style: 2, width: 1 },
            },
            rightPriceScale: {
                borderColor: '#21262d',
                scaleMargins: { top: 0.05, bottom: 0.05 },
            },
            timeScale: {
                borderColor: '#21262d',
                timeVisible: true,
                secondsVisible: false,
            },
        });

        const candleSeries = chart.addSeries(CandlestickSeries, {
            upColor: COLORS.up,
            downColor: COLORS.down,
            borderUpColor: COLORS.up,
            borderDownColor: COLORS.down,
            wickUpColor: COLORS.up,
            wickDownColor: COLORS.down,
        });

        mainChartRef.current = chart;
        seriesRef.current.candles = candleSeries;

        const resizeObserver = new ResizeObserver(entries => {
            const { width } = entries[0].contentRect;
            chart.applyOptions({ width });
        });
        resizeObserver.observe(mainContainerRef.current);

        return () => {
            resizeObserver.disconnect();
            chart.remove();
            mainChartRef.current = null;
            seriesRef.current = {};
        };
    }, []);

    // Update data and overlays
    useEffect(() => {
        const chart = mainChartRef.current;
        const series = seriesRef.current;
        if (!chart || !series.candles) return;

        series.candles.setData(chartData);

        // Clean previous overlays
        ['sma20', 'sma50', 'ema9', 'ema21', 'bbUpper', 'bbMiddle', 'bbLower', 'vwap'].forEach(k => {
            if (series[k]) {
                chart.removeSeries(series[k]);
                delete series[k];
            }
        });

        const mkLine = (key, color, width = 1.5) => {
            const s = chart.addSeries(LineSeries, {
                color, lineWidth: width, priceLineVisible: false,
                lastValueVisible: false,
            });
            series[key] = s;
            return s;
        };

        const toLD = (values) => toLineData(values, chartData);

        if (overlays.sma20) mkLine('sma20', COLORS.sma20).setData(toLD(calcSMA(data, 20)));
        if (overlays.sma50) mkLine('sma50', COLORS.sma50).setData(toLD(calcSMA(data, 50)));
        if (overlays.ema9) mkLine('ema9', COLORS.ema9, 1).setData(toLD(calcEMA(data, 9)));
        if (overlays.ema21) mkLine('ema21', COLORS.ema21, 1).setData(toLD(calcEMA(data, 21)));

        if (overlays.bb) {
            const bb = calcBollingerBands(data);
            mkLine('bbUpper', COLORS.bbUpper, 1).setData(toLD(bb.upper));
            mkLine('bbMiddle', COLORS.bbMiddle, 1).setData(toLD(bb.middle));
            mkLine('bbLower', COLORS.bbLower, 1).setData(toLD(bb.lower));
        }

        if (overlays.vwap) mkLine('vwap', COLORS.vwap, 1.5).setData(toLD(calcVWAP(data)));

        chart.timeScale().scrollToRealTime();
    }, [data, chartData, overlays]);

    return (
        <div className="chart-container">
            <div ref={mainContainerRef} style={{ borderRadius: 8, overflow: 'hidden' }} />

            {panels.rsi && <RSIPanel data={data} chartData={chartData} />}
            {panels.macd && <MACDPanel data={data} chartData={chartData} />}
            {panels.stoch && <StochPanel data={data} chartData={chartData} />}
            {panels.atr && <ATRPanel data={data} chartData={chartData} />}
            {panels.volume && <VolumePanel data={data} chartData={chartData} />}
        </div>
    );
}

// ── RSI Panel ──
function RSIPanel({ data, chartData }) {
    const containerRef = useRef(null);
    const chartInstanceRef = useRef(null);
    const seriesRefs = useRef([]);

    useEffect(() => {
        if (!containerRef.current) return;
        const chart = createSubChart(containerRef.current);
        chartInstanceRef.current = chart;
        const ro = new ResizeObserver(e => chart.applyOptions({ width: e[0].contentRect.width }));
        ro.observe(containerRef.current);
        return () => { ro.disconnect(); chart.remove(); };
    }, []);

    useEffect(() => {
        const chart = chartInstanceRef.current;
        if (!chart || !chartData.length) return;

        seriesRefs.current.forEach(s => { try { chart.removeSeries(s); } catch {} });
        seriesRefs.current = [];

        const rsi = calcRSI(data);

        // Zone lines
        const ob70 = chart.addSeries(LineSeries, { color: '#f8514944', lineWidth: 1, lineStyle: 2, priceLineVisible: false, lastValueVisible: false });
        ob70.setData(chartData.map(d => ({ time: d.time, value: 70 })));
        seriesRefs.current.push(ob70);

        const os30 = chart.addSeries(LineSeries, { color: '#3fb95044', lineWidth: 1, lineStyle: 2, priceLineVisible: false, lastValueVisible: false });
        os30.setData(chartData.map(d => ({ time: d.time, value: 30 })));
        seriesRefs.current.push(os30);

        const mid50 = chart.addSeries(LineSeries, { color: '#484f5844', lineWidth: 1, lineStyle: 2, priceLineVisible: false, lastValueVisible: false });
        mid50.setData(chartData.map(d => ({ time: d.time, value: 50 })));
        seriesRefs.current.push(mid50);

        // RSI line
        const rsiLine = chart.addSeries(LineSeries, { color: '#a371f7', lineWidth: 2, priceLineVisible: false, lastValueVisible: true });
        rsiLine.setData(toLineData(rsi, chartData));
        seriesRefs.current.push(rsiLine);

        chart.timeScale().scrollToRealTime();
    }, [data, chartData]);

    return (
        <div className="indicator-panel">
            <div className="indicator-panel-label">RSI (14)</div>
            <div ref={containerRef} style={{ borderRadius: 6, overflow: 'hidden' }} />
        </div>
    );
}

// ── MACD Panel ──
function MACDPanel({ data, chartData }) {
    const containerRef = useRef(null);
    const chartInstanceRef = useRef(null);
    const seriesRefs = useRef([]);

    useEffect(() => {
        if (!containerRef.current) return;
        const chart = createSubChart(containerRef.current);
        chartInstanceRef.current = chart;
        const ro = new ResizeObserver(e => chart.applyOptions({ width: e[0].contentRect.width }));
        ro.observe(containerRef.current);
        return () => { ro.disconnect(); chart.remove(); };
    }, []);

    useEffect(() => {
        const chart = chartInstanceRef.current;
        if (!chart || !chartData.length) return;

        seriesRefs.current.forEach(s => { try { chart.removeSeries(s); } catch {} });
        seriesRefs.current = [];

        const macd = calcMACD(data);

        // Histogram
        const histData = macd.hist.map((v, i) => chartData[i] ? {
            time: chartData[i].time,
            value: v,
            color: v >= 0 ? '#3fb95088' : '#f8514988',
        } : null).filter(Boolean);

        const histSeries = chart.addSeries(HistogramSeries, {
            priceLineVisible: false,
            lastValueVisible: false,
            priceFormat: { type: 'price', precision: 4, minMove: 0.0001 },
        });
        histSeries.setData(histData);
        seriesRefs.current.push(histSeries);

        // MACD line
        const macdLine = chart.addSeries(LineSeries, { color: '#58a6ff', lineWidth: 1.5, priceLineVisible: false, lastValueVisible: false });
        macdLine.setData(toLineData(macd.macd, chartData));
        seriesRefs.current.push(macdLine);

        // Signal line
        const signalLine = chart.addSeries(LineSeries, { color: '#f0883e', lineWidth: 1.5, priceLineVisible: false, lastValueVisible: false });
        signalLine.setData(toLineData(macd.signal, chartData));
        seriesRefs.current.push(signalLine);

        // Zero line
        const zeroLine = chart.addSeries(LineSeries, { color: '#484f5844', lineWidth: 1, lineStyle: 2, priceLineVisible: false, lastValueVisible: false });
        zeroLine.setData(chartData.map(d => ({ time: d.time, value: 0 })));
        seriesRefs.current.push(zeroLine);

        chart.timeScale().scrollToRealTime();
    }, [data, chartData]);

    return (
        <div className="indicator-panel">
            <div className="indicator-panel-label">MACD (12, 26, 9)</div>
            <div ref={containerRef} style={{ borderRadius: 6, overflow: 'hidden' }} />
        </div>
    );
}

// ── Stochastic Panel ──
function StochPanel({ data, chartData }) {
    const containerRef = useRef(null);
    const chartInstanceRef = useRef(null);
    const seriesRefs = useRef([]);

    useEffect(() => {
        if (!containerRef.current) return;
        const chart = createSubChart(containerRef.current);
        chartInstanceRef.current = chart;
        const ro = new ResizeObserver(e => chart.applyOptions({ width: e[0].contentRect.width }));
        ro.observe(containerRef.current);
        return () => { ro.disconnect(); chart.remove(); };
    }, []);

    useEffect(() => {
        const chart = chartInstanceRef.current;
        if (!chart || !chartData.length) return;

        seriesRefs.current.forEach(s => { try { chart.removeSeries(s); } catch {} });
        seriesRefs.current = [];

        const stoch = calcStochastic(data);

        const ob80 = chart.addSeries(LineSeries, { color: '#f8514944', lineWidth: 1, lineStyle: 2, priceLineVisible: false, lastValueVisible: false });
        ob80.setData(chartData.map(d => ({ time: d.time, value: 80 })));
        seriesRefs.current.push(ob80);

        const os20 = chart.addSeries(LineSeries, { color: '#3fb95044', lineWidth: 1, lineStyle: 2, priceLineVisible: false, lastValueVisible: false });
        os20.setData(chartData.map(d => ({ time: d.time, value: 20 })));
        seriesRefs.current.push(os20);

        const kLine = chart.addSeries(LineSeries, { color: '#58a6ff', lineWidth: 2, priceLineVisible: false, lastValueVisible: true });
        kLine.setData(toLineData(stoch.k, chartData));
        seriesRefs.current.push(kLine);

        const dLine = chart.addSeries(LineSeries, { color: '#f0883e', lineWidth: 1.5, priceLineVisible: false, lastValueVisible: true });
        dLine.setData(toLineData(stoch.d, chartData));
        seriesRefs.current.push(dLine);

        chart.timeScale().scrollToRealTime();
    }, [data, chartData]);

    return (
        <div className="indicator-panel">
            <div className="indicator-panel-label">Estocastico (14, 3)</div>
            <div ref={containerRef} style={{ borderRadius: 6, overflow: 'hidden' }} />
        </div>
    );
}

// ── ATR Panel ──
function ATRPanel({ data, chartData }) {
    const containerRef = useRef(null);
    const chartInstanceRef = useRef(null);
    const seriesRefs = useRef([]);

    useEffect(() => {
        if (!containerRef.current) return;
        const chart = createSubChart(containerRef.current, 120);
        chartInstanceRef.current = chart;
        const ro = new ResizeObserver(e => chart.applyOptions({ width: e[0].contentRect.width }));
        ro.observe(containerRef.current);
        return () => { ro.disconnect(); chart.remove(); };
    }, []);

    useEffect(() => {
        const chart = chartInstanceRef.current;
        if (!chart || !chartData.length) return;

        seriesRefs.current.forEach(s => { try { chart.removeSeries(s); } catch {} });
        seriesRefs.current = [];

        const atr = calcATR(data);
        const atrLine = chart.addSeries(LineSeries, { color: '#d29922', lineWidth: 2, priceLineVisible: false, lastValueVisible: true });
        atrLine.setData(toLineData(atr, chartData));
        seriesRefs.current.push(atrLine);

        chart.timeScale().scrollToRealTime();
    }, [data, chartData]);

    return (
        <div className="indicator-panel">
            <div className="indicator-panel-label">ATR (14)</div>
            <div ref={containerRef} style={{ borderRadius: 6, overflow: 'hidden' }} />
        </div>
    );
}

// ── Volume Panel ──
function VolumePanel({ data, chartData }) {
    const containerRef = useRef(null);
    const chartInstanceRef = useRef(null);
    const seriesRefs = useRef([]);

    useEffect(() => {
        if (!containerRef.current) return;
        const chart = createSubChart(containerRef.current, 120);
        chartInstanceRef.current = chart;
        const ro = new ResizeObserver(e => chart.applyOptions({ width: e[0].contentRect.width }));
        ro.observe(containerRef.current);
        return () => { ro.disconnect(); chart.remove(); };
    }, []);

    useEffect(() => {
        const chart = chartInstanceRef.current;
        if (!chart || !chartData.length) return;

        seriesRefs.current.forEach(s => { try { chart.removeSeries(s); } catch {} });
        seriesRefs.current = [];

        const volData = data.map((d, i) => chartData[i] ? {
            time: chartData[i].time,
            value: d.volume || 0,
            color: d.close >= d.open ? '#3fb95066' : '#f8514966',
        } : null).filter(Boolean);

        const volSeries = chart.addSeries(HistogramSeries, {
            priceLineVisible: false,
            lastValueVisible: false,
            priceFormat: { type: 'volume' },
        });
        volSeries.setData(volData);
        seriesRefs.current.push(volSeries);

        chart.timeScale().scrollToRealTime();
    }, [data, chartData]);

    return (
        <div className="indicator-panel">
            <div className="indicator-panel-label">Volumen</div>
            <div ref={containerRef} style={{ borderRadius: 6, overflow: 'hidden' }} />
        </div>
    );
}
