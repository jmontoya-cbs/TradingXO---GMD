// ═══════════════════════════════════════════════════════
// INDICADORES TÉCNICOS - Cálculos puros
// ═══════════════════════════════════════════════════════

export const calcSMA = (data, period) => {
    const r = [];
    for (let i = 0; i < data.length; i++) {
        if (i < period - 1) { r.push(null); continue; }
        let s = 0;
        for (let j = 0; j < period; j++) s += data[i - j].close;
        r.push(s / period);
    }
    return r;
};

export const calcEMA = (data, period) => {
    const r = [];
    const k = 2 / (period + 1);
    for (let i = 0; i < data.length; i++) {
        if (i === 0) { r.push(data[i].close); continue; }
        r.push(data[i].close * k + r[i - 1] * (1 - k));
    }
    return r;
};

export const calcRSI = (data, period = 14) => {
    const r = [];
    let avgG = 0, avgL = 0;
    for (let i = 0; i < data.length; i++) {
        if (i === 0) { r.push(50); continue; }
        const d = data[i].close - data[i - 1].close;
        const g = d > 0 ? d : 0, l = d < 0 ? -d : 0;
        if (i <= period) {
            avgG += g / period;
            avgL += l / period;
            if (i === period) r.push(avgL === 0 ? 100 : 100 - 100 / (1 + avgG / avgL));
            else r.push(null);
        } else {
            avgG = (avgG * (period - 1) + g) / period;
            avgL = (avgL * (period - 1) + l) / period;
            r.push(avgL === 0 ? 100 : 100 - 100 / (1 + avgG / avgL));
        }
    }
    return r;
};

export const calcMACD = (data, fastP = 12, slowP = 26, sigP = 9) => {
    const eFast = calcEMA(data, fastP);
    const eSlow = calcEMA(data, slowP);
    const macd = eFast.map((v, i) => v - eSlow[i]);
    const signal = [];
    const k = 2 / (sigP + 1);
    for (let i = 0; i < macd.length; i++) {
        if (i === 0) signal.push(macd[i]);
        else signal.push(macd[i] * k + signal[i - 1] * (1 - k));
    }
    const hist = macd.map((v, i) => v - signal[i]);
    return { macd, signal, hist };
};

export const calcBollingerBands = (data, period = 20, mult = 2) => {
    const sma = calcSMA(data, period);
    const upper = [], lower = [];
    for (let i = 0; i < data.length; i++) {
        if (sma[i] === null) { upper.push(null); lower.push(null); continue; }
        let variance = 0;
        for (let j = 0; j < period; j++) variance += Math.pow(data[i - j].close - sma[i], 2);
        const sd = Math.sqrt(variance / period);
        upper.push(sma[i] + mult * sd);
        lower.push(sma[i] - mult * sd);
    }
    return { upper, middle: sma, lower };
};

export const calcStochastic = (data, kPeriod = 14, dPeriod = 3) => {
    const kArr = [];
    for (let i = 0; i < data.length; i++) {
        if (i < kPeriod - 1) { kArr.push(null); continue; }
        let hi = -Infinity, lo = Infinity;
        for (let j = 0; j < kPeriod; j++) {
            hi = Math.max(hi, data[i - j].high);
            lo = Math.min(lo, data[i - j].low);
        }
        kArr.push(hi === lo ? 50 : ((data[i].close - lo) / (hi - lo)) * 100);
    }
    const dArr = [];
    for (let i = 0; i < kArr.length; i++) {
        if (i < kPeriod - 1 + dPeriod - 1 || kArr[i] === null) { dArr.push(null); continue; }
        let s = 0;
        for (let j = 0; j < dPeriod; j++) s += kArr[i - j];
        dArr.push(s / dPeriod);
    }
    return { k: kArr, d: dArr };
};

export const calcATR = (data, period = 14) => {
    const r = [];
    for (let i = 0; i < data.length; i++) {
        if (i === 0) { r.push(data[i].high - data[i].low); continue; }
        const tr = Math.max(
            data[i].high - data[i].low,
            Math.abs(data[i].high - data[i - 1].close),
            Math.abs(data[i].low - data[i - 1].close)
        );
        if (i < period) r.push(null);
        else if (i === period) {
            let s = tr;
            for (let j = 1; j < period; j++) {
                const t = Math.max(
                    data[i - j].high - data[i - j].low,
                    Math.abs(data[i - j].high - data[i - j - 1].close),
                    Math.abs(data[i - j].low - data[i - j - 1].close)
                );
                s += t;
            }
            r.push(s / period);
        } else {
            r.push((r[i - 1] * (period - 1) + tr) / period);
        }
    }
    return r;
};

// Ichimoku Cloud
export const calcIchimoku = (data, tenkanP = 9, kijunP = 26, senkouBP = 52) => {
    const midPoint = (arr, start, period) => {
        let hi = -Infinity, lo = Infinity;
        for (let j = 0; j < period && start - j >= 0; j++) {
            hi = Math.max(hi, arr[start - j].high);
            lo = Math.min(lo, arr[start - j].low);
        }
        return (hi + lo) / 2;
    };

    const tenkan = [], kijun = [], senkouA = [], senkouB = [], chikou = [];

    for (let i = 0; i < data.length; i++) {
        tenkan.push(i >= tenkanP - 1 ? midPoint(data, i, tenkanP) : null);
        kijun.push(i >= kijunP - 1 ? midPoint(data, i, kijunP) : null);

        if (tenkan[i] !== null && kijun[i] !== null) {
            senkouA.push((tenkan[i] + kijun[i]) / 2);
        } else {
            senkouA.push(null);
        }

        senkouB.push(i >= senkouBP - 1 ? midPoint(data, i, senkouBP) : null);
        chikou.push(data[i].close);
    }

    return { tenkan, kijun, senkouA, senkouB, chikou };
};

// Williams %R
export const calcWilliamsR = (data, period = 14) => {
    const r = [];
    for (let i = 0; i < data.length; i++) {
        if (i < period - 1) { r.push(null); continue; }
        let hi = -Infinity, lo = Infinity;
        for (let j = 0; j < period; j++) {
            hi = Math.max(hi, data[i - j].high);
            lo = Math.min(lo, data[i - j].low);
        }
        r.push(hi === lo ? -50 : ((hi - data[i].close) / (hi - lo)) * -100);
    }
    return r;
};

// Pivot Points (Standard)
export const calcPivotPoints = (data) => {
    if (data.length === 0) return null;
    const last = data[data.length - 1];
    const pivot = (last.high + last.low + last.close) / 3;
    return {
        pivot,
        r1: 2 * pivot - last.low,
        r2: pivot + (last.high - last.low),
        r3: last.high + 2 * (pivot - last.low),
        s1: 2 * pivot - last.high,
        s2: pivot - (last.high - last.low),
        s3: last.low - 2 * (last.high - pivot),
    };
};

// Volume Weighted Average Price (approximation per-candle)
export const calcVWAP = (data) => {
    const r = [];
    let cumTPV = 0, cumVol = 0;
    for (let i = 0; i < data.length; i++) {
        const tp = (data[i].high + data[i].low + data[i].close) / 3;
        const vol = data[i].volume || 1;
        cumTPV += tp * vol;
        cumVol += vol;
        r.push(cumTPV / cumVol);
    }
    return r;
};