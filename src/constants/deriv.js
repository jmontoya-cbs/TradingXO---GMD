// ═══════════════════════════════════════════════════════
// CONSTANTES - Deriv API
// ═══════════════════════════════════════════════════════

export const DERIV_WS_URL = 'wss://ws.derivws.com/websockets/v3?app_id=1089';

export const DERIV_SYMBOLS = {
    'Indices Sinteticos': [
        { value: 'R_10', label: 'Volatility 10 Index' },
        { value: 'R_25', label: 'Volatility 25 Index' },
        { value: 'R_50', label: 'Volatility 50 Index' },
        { value: 'R_75', label: 'Volatility 75 Index' },
        { value: 'R_100', label: 'Volatility 100 Index' },
        { value: '1HZ10V', label: 'Volatility 10 (1s)' },
        { value: '1HZ25V', label: 'Volatility 25 (1s)' },
        { value: '1HZ50V', label: 'Volatility 50 (1s)' },
        { value: '1HZ75V', label: 'Volatility 75 (1s)' },
        { value: '1HZ100V', label: 'Volatility 100 (1s)' },
    ],
    'Crash / Boom': [
        { value: 'BOOM1000', label: 'Boom 1000 Index' },
        { value: 'BOOM500', label: 'Boom 500 Index' },
        { value: 'CRASH1000', label: 'Crash 1000 Index' },
        { value: 'CRASH500', label: 'Crash 500 Index' },
    ],
    'Step / Range': [
        { value: 'stpRNG', label: 'Step Index' },
        { value: 'RDBULL', label: 'Range Break 100' },
        { value: 'RDBEAR', label: 'Range Break 200' },
    ],
    'Forex Majors': [
        { value: 'frxEURUSD', label: 'EUR/USD' },
        { value: 'frxGBPUSD', label: 'GBP/USD' },
        { value: 'frxUSDJPY', label: 'USD/JPY' },
        { value: 'frxAUDUSD', label: 'AUD/USD' },
        { value: 'frxUSDCAD', label: 'USD/CAD' },
        { value: 'frxUSDCHF', label: 'USD/CHF' },
        { value: 'frxNZDUSD', label: 'NZD/USD' },
    ],
    'Forex Minors': [
        { value: 'frxEURGBP', label: 'EUR/GBP' },
        { value: 'frxEURJPY', label: 'EUR/JPY' },
        { value: 'frxGBPJPY', label: 'GBP/JPY' },
        { value: 'frxAUDJPY', label: 'AUD/JPY' },
        { value: 'frxAUDCAD', label: 'AUD/CAD' },
        { value: 'frxEURAUD', label: 'EUR/AUD' },
    ],
};

export const TIMEFRAMES = [
    { value: 60, label: '1m' },
    { value: 300, label: '5m' },
    { value: 900, label: '15m' },
    { value: 1800, label: '30m' },
    { value: 3600, label: '1H' },
    { value: 14400, label: '4H' },
    { value: 86400, label: '1D' },
];

// Find display label for a symbol value
export const getSymbolLabel = (value) => {
    for (const group of Object.values(DERIV_SYMBOLS)) {
        const found = group.find(s => s.value === value);
        if (found) return found.label;
    }
    return value;
};

// Find display label for a timeframe value
export const getTimeframeLabel = (value) => {
    const found = TIMEFRAMES.find(t => t.value === value);
    return found ? found.label : `${value}s`;
};
