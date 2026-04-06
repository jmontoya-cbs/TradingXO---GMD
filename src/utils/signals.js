// ═══════════════════════════════════════════════════════
// SIGNAL ENGINE v2 - Multi-indicator confluence system
// ═══════════════════════════════════════════════════════

import {
    calcRSI, calcMACD, calcBollingerBands, calcStochastic,
    calcSMA, calcEMA, calcATR, calcWilliamsR, calcPivotPoints
} from './indicators';

/**
 * Generates trading signals based on multi-indicator confluence.
 * Each signal has a weight contributing to the final score.
 *
 * @param {Array} data - Array of candles {open, high, low, close, volume}
 * @returns {Object} { overall, score, signals[], pivots, action }
 */
export const generateSignals = (data) => {
    if (data.length < 52) {
        return { overall: 'WAIT', score: 0, signals: [], pivots: null, action: 'WAIT' };
    }

    const i = data.length - 1;
    const signals = [];
    let score = 0;

    // ── RSI ──
    const rsi = calcRSI(data);
    if (rsi[i] !== null) {
        if (rsi[i] < 30) {
            signals.push({ name: 'RSI (14)', signal: 'BUY', detail: `RSI = ${rsi[i].toFixed(1)} — Oversold (strong reversal zone)`, weight: 2 });
            score += 2;
        } else if (rsi[i] > 70) {
            signals.push({ name: 'RSI (14)', signal: 'SELL', detail: `RSI = ${rsi[i].toFixed(1)} — Overbought (strong reversal zone)`, weight: 2 });
            score -= 2;
        } else if (rsi[i] < 40) {
            signals.push({ name: 'RSI (14)', signal: 'BUY', detail: `RSI = ${rsi[i].toFixed(1)} — Low zone, building bullish pressure`, weight: 1 });
            score += 1;
        } else if (rsi[i] > 60) {
            signals.push({ name: 'RSI (14)', signal: 'SELL', detail: `RSI = ${rsi[i].toFixed(1)} — High zone, bearish pressure building`, weight: 1 });
            score -= 1;
        } else {
            signals.push({ name: 'RSI (14)', signal: 'WAIT', detail: `RSI = ${rsi[i].toFixed(1)} — Neutral zone`, weight: 0 });
        }
    }

    // ── RSI Divergence (advanced) ──
    if (i >= 10 && rsi[i] !== null && rsi[i - 10] !== null) {
        const priceUp = data[i].close > data[i - 10].close;
        const rsiUp = rsi[i] > rsi[i - 10];
        if (priceUp && !rsiUp && rsi[i] > 60) {
            signals.push({ name: 'RSI Divergence', signal: 'SELL', detail: 'Bearish divergence: price up, RSI down', weight: 1 });
            score -= 1;
        } else if (!priceUp && rsiUp && rsi[i] < 40) {
            signals.push({ name: 'RSI Divergence', signal: 'BUY', detail: 'Bullish divergence: price down, RSI up', weight: 1 });
            score += 1;
        }
    }

    // ── MACD ──
    const macd = calcMACD(data);
    if (macd.hist[i] > 0 && macd.hist[i - 1] <= 0) {
        signals.push({ name: 'MACD', signal: 'BUY', detail: 'Bullish histogram crossover (momentum shift)', weight: 3 });
        score += 3;
    } else if (macd.hist[i] < 0 && macd.hist[i - 1] >= 0) {
        signals.push({ name: 'MACD', signal: 'SELL', detail: 'Bearish histogram crossover (momentum shift)', weight: 3 });
        score -= 3;
    } else if (macd.hist[i] > 0) {
        // Check if histogram is growing or shrinking
        const growing = macd.hist[i] > macd.hist[i - 1];
        signals.push({ name: 'MACD', signal: 'BUY',
            detail: `Positive histogram ${growing ? '(growing — strong momentum)' : '(shrinking — weakening)'}`,
            weight: growing ? 2 : 1 });
        score += growing ? 2 : 1;
    } else {
        const growing = Math.abs(macd.hist[i]) > Math.abs(macd.hist[i - 1]);
        signals.push({ name: 'MACD', signal: 'SELL',
            detail: `Negative histogram ${growing ? '(growing — strong momentum)' : '(shrinking — weakening)'}`,
            weight: growing ? 2 : 1 });
        score -= growing ? 2 : 1;
    }

    // ── MACD Divergence ──
    if (i >= 5) {
        const priceUp = data[i].close > data[i - 5].close;
        const macdUp = macd.macd[i] > macd.macd[i - 5];
        if (priceUp && !macdUp) {
            signals.push({ name: 'MACD Divergence', signal: 'SELL', detail: 'Bearish: price rising, MACD falling (hidden weakness)', weight: 2 });
            score -= 2;
        } else if (!priceUp && macdUp) {
            signals.push({ name: 'MACD Divergence', signal: 'BUY', detail: 'Bullish: price falling, MACD rising (hidden strength)', weight: 2 });
            score += 2;
        }
    }

    // ── Bollinger Bands ──
    const bb = calcBollingerBands(data);
    if (bb.lower[i] !== null) {
        const bbWidth = (bb.upper[i] - bb.lower[i]) / bb.middle[i] * 100;
        if (data[i].close <= bb.lower[i]) {
            signals.push({ name: 'Bollinger', signal: 'BUY', detail: `Price at lower band (width: ${bbWidth.toFixed(1)}%) — statistical extreme`, weight: 2 });
            score += 2;
        } else if (data[i].close >= bb.upper[i]) {
            signals.push({ name: 'Bollinger', signal: 'SELL', detail: `Price at upper band (width: ${bbWidth.toFixed(1)}%) — statistical extreme`, weight: 2 });
            score -= 2;
        } else if (bbWidth < 2) {
            signals.push({ name: 'Bollinger', signal: 'WAIT', detail: `Squeeze detected (width: ${bbWidth.toFixed(1)}%) — explosive move incoming`, weight: 0 });
        } else {
            // Check price position within bands
            const pctB = (data[i].close - bb.lower[i]) / (bb.upper[i] - bb.lower[i]);
            if (pctB < 0.2) {
                signals.push({ name: 'Bollinger', signal: 'BUY', detail: `Near lower band (${(pctB * 100).toFixed(0)}% of range)`, weight: 1 });
                score += 1;
            } else if (pctB > 0.8) {
                signals.push({ name: 'Bollinger', signal: 'SELL', detail: `Near upper band (${(pctB * 100).toFixed(0)}% of range)`, weight: 1 });
                score -= 1;
            } else {
                signals.push({ name: 'Bollinger', signal: 'WAIT', detail: `Mid-band (width: ${bbWidth.toFixed(1)}%)`, weight: 0 });
            }
        }
    }

    // ── Stochastic ──
    const stoch = calcStochastic(data);
    if (stoch.k[i] !== null && stoch.d[i] !== null) {
        if (stoch.k[i] < 20 && stoch.k[i] > stoch.d[i]) {
            signals.push({ name: 'Stochastic', signal: 'BUY', detail: `%K=${stoch.k[i].toFixed(1)} crossed above %D in oversold — strong reversal`, weight: 2 });
            score += 2;
        } else if (stoch.k[i] > 80 && stoch.k[i] < stoch.d[i]) {
            signals.push({ name: 'Stochastic', signal: 'SELL', detail: `%K=${stoch.k[i].toFixed(1)} crossed below %D in overbought — strong reversal`, weight: 2 });
            score -= 2;
        } else if (stoch.k[i] < 20) {
            signals.push({ name: 'Stochastic', signal: 'BUY', detail: `%K=${stoch.k[i].toFixed(1)} in oversold zone`, weight: 1 });
            score += 1;
        } else if (stoch.k[i] > 80) {
            signals.push({ name: 'Stochastic', signal: 'SELL', detail: `%K=${stoch.k[i].toFixed(1)} in overbought zone`, weight: 1 });
            score -= 1;
        } else {
            signals.push({ name: 'Stochastic', signal: 'WAIT', detail: `%K=${stoch.k[i].toFixed(1)}, %D=${stoch.d[i].toFixed(1)} — neutral`, weight: 0 });
        }
    }

    // ── EMA Cross (9/21) ──
    const ema9 = calcEMA(data, 9);
    const ema21 = calcEMA(data, 21);
    if (ema9[i] > ema21[i] && ema9[i - 1] <= ema21[i - 1]) {
        signals.push({ name: 'EMA 9/21', signal: 'BUY', detail: 'Golden Cross — Strong bullish signal', weight: 3 });
        score += 3;
    } else if (ema9[i] < ema21[i] && ema9[i - 1] >= ema21[i - 1]) {
        signals.push({ name: 'EMA 9/21', signal: 'SELL', detail: 'Death Cross — Strong bearish signal', weight: 3 });
        score -= 3;
    } else if (ema9[i] > ema21[i]) {
        // Measure separation strength
        const separation = ((ema9[i] - ema21[i]) / ema21[i]) * 100;
        signals.push({ name: 'EMA 9/21', signal: 'BUY',
            detail: `EMA9 above EMA21 (spread: ${separation.toFixed(2)}%)`, weight: 1 });
        score += 1;
    } else {
        const separation = ((ema21[i] - ema9[i]) / ema21[i]) * 100;
        signals.push({ name: 'EMA 9/21', signal: 'SELL',
            detail: `EMA9 below EMA21 (spread: ${separation.toFixed(2)}%)`, weight: 1 });
        score -= 1;
    }

    // ── Trend (SMA 20/50) ──
    const sma20 = calcSMA(data, 20);
    const sma50 = calcSMA(data, 50);
    if (sma20[i] && sma50[i]) {
        if (data[i].close > sma20[i] && sma20[i] > sma50[i]) {
            signals.push({ name: 'Trend', signal: 'BUY', detail: 'Price > SMA20 > SMA50 — Bullish alignment', weight: 2 });
            score += 2;
        } else if (data[i].close < sma20[i] && sma20[i] < sma50[i]) {
            signals.push({ name: 'Trend', signal: 'SELL', detail: 'Price < SMA20 < SMA50 — Bearish alignment', weight: 2 });
            score -= 2;
        } else {
            signals.push({ name: 'Trend', signal: 'WAIT', detail: 'No clear trend — moving averages intertwined', weight: 0 });
        }
    }

    // ── Williams %R ──
    const willR = calcWilliamsR(data);
    if (willR[i] !== null) {
        if (willR[i] < -80) {
            signals.push({ name: 'Williams %R', signal: 'BUY', detail: `%R = ${willR[i].toFixed(1)} — Oversold`, weight: 1 });
            score += 1;
        } else if (willR[i] > -20) {
            signals.push({ name: 'Williams %R', signal: 'SELL', detail: `%R = ${willR[i].toFixed(1)} — Overbought`, weight: 1 });
            score -= 1;
        } else {
            signals.push({ name: 'Williams %R', signal: 'WAIT', detail: `%R = ${willR[i].toFixed(1)} — Neutral`, weight: 0 });
        }
    }

    // ── Price Action: Support/Resistance proximity ──
    if (i >= 20) {
        let recentHigh = -Infinity, recentLow = Infinity;
        for (let j = i - 20; j < i; j++) {
            recentHigh = Math.max(recentHigh, data[j].high);
            recentLow = Math.min(recentLow, data[j].low);
        }
        const range = recentHigh - recentLow;
        const distToHigh = (recentHigh - data[i].close) / range;
        const distToLow = (data[i].close - recentLow) / range;

        if (distToLow < 0.1) {
            signals.push({ name: 'Support Zone', signal: 'BUY', detail: `Price near 20-period low (${(distToLow * 100).toFixed(0)}% from bottom)`, weight: 1 });
            score += 1;
        } else if (distToHigh < 0.1) {
            signals.push({ name: 'Resistance Zone', signal: 'SELL', detail: `Price near 20-period high (${(distToHigh * 100).toFixed(0)}% from top)`, weight: 1 });
            score -= 1;
        }
    }

    // ── Volatility ATR (informational) ──
    const atr = calcATR(data);
    if (atr[i] !== null) {
        const atrPct = (atr[i] / data[i].close) * 100;
        signals.push({
            name: 'ATR (Volatility)',
            signal: 'WAIT',
            detail: `ATR = ${atr[i].toFixed(4)} (${atrPct.toFixed(2)}% of price) — ${atrPct > 1 ? 'High volatility' : 'Normal volatility'}`,
            weight: 0,
            extra: { atr: atr[i], atrPct }
        });
    }

    // ── Calculate Final Score ──
    const maxScore = signals.reduce((a, s) => a + Math.abs(s.weight), 0) || 1;
    const pct = (score / maxScore) * 100;

    // ── Determine overall action with trend filter ──
    let overall = 'WAIT';
    let action = 'WAIT';

    // Count how many indicators agree
    const buyCount = signals.filter(s => s.signal === 'BUY').length;
    const sellCount = signals.filter(s => s.signal === 'SELL').length;
    const totalSignals = buyCount + sellCount;
    const agreement = totalSignals > 0 ? Math.max(buyCount, sellCount) / totalSignals : 0;

    if (pct > 50 && agreement > 0.6) {
        overall = 'STRONG BUY';
        action = 'BUY';
    } else if (pct > 20 && buyCount > sellCount) {
        overall = 'BUY';
        action = 'BUY';
    } else if (pct < -50 && agreement > 0.6) {
        overall = 'STRONG SELL';
        action = 'SELL';
    } else if (pct < -20 && sellCount > buyCount) {
        overall = 'SELL';
        action = 'SELL';
    } else {
        overall = 'WAIT';
        action = 'WAIT';
    }

    // ── Pivot Points ──
    const pivots = calcPivotPoints(data);

    return { overall, score: pct, signals, pivots, action, buyCount, sellCount };
};

/**
 * Detects basic candlestick patterns
 */
export const detectCandlePatterns = (data) => {
    if (data.length < 3) return [];
    const patterns = [];
    const i = data.length - 1;
    const c = data[i], p = data[i - 1];

    const bodySize = Math.abs(c.close - c.open);
    const totalRange = c.high - c.low;
    const upperWick = c.high - Math.max(c.open, c.close);
    const lowerWick = Math.min(c.open, c.close) - c.low;

    // Doji
    if (totalRange > 0 && bodySize / totalRange < 0.1) {
        patterns.push({ name: 'Doji', type: 'WAIT', detail: 'Market indecision — wait for next candle' });
    }

    // Hammer / Hanging Man
    if (lowerWick > bodySize * 2 && upperWick < bodySize * 0.5) {
        if (p.close > p.open) {
            patterns.push({ name: 'Hanging Man', type: 'SELL', detail: 'Potential bearish reversal after uptrend' });
        } else {
            patterns.push({ name: 'Hammer', type: 'BUY', detail: 'Potential bullish reversal after downtrend' });
        }
    }

    // Shooting Star / Inverted Hammer
    if (upperWick > bodySize * 2 && lowerWick < bodySize * 0.5) {
        if (p.close < p.open) {
            patterns.push({ name: 'Inverted Hammer', type: 'BUY', detail: 'Potential bullish reversal' });
        } else {
            patterns.push({ name: 'Shooting Star', type: 'SELL', detail: 'Potential bearish reversal' });
        }
    }

    // Engulfing
    if (i >= 1) {
        const pBody = Math.abs(p.close - p.open);
        if (c.close > c.open && p.close < p.open && bodySize > pBody && c.close > p.open && c.open < p.close) {
            patterns.push({ name: 'Bullish Engulfing', type: 'BUY', detail: 'Strong bullish reversal — buyers overwhelmed sellers' });
        }
        if (c.close < c.open && p.close > p.open && bodySize > pBody && c.open > p.close && c.close < p.open) {
            patterns.push({ name: 'Bearish Engulfing', type: 'SELL', detail: 'Strong bearish reversal — sellers overwhelmed buyers' });
        }
    }

    // Morning/Evening Star (3-candle pattern)
    if (i >= 2) {
        const pp = data[i - 2];
        const ppBody = Math.abs(pp.close - pp.open);
        const pBodySize = Math.abs(p.close - p.open);

        // Morning Star
        if (pp.close < pp.open && ppBody > totalRange * 0.3 &&
            pBodySize < ppBody * 0.3 &&
            c.close > c.open && bodySize > ppBody * 0.3 &&
            c.close > (pp.open + pp.close) / 2) {
            patterns.push({ name: 'Morning Star', type: 'BUY', detail: 'Strong 3-candle bullish reversal pattern' });
        }

        // Evening Star
        if (pp.close > pp.open && ppBody > totalRange * 0.3 &&
            pBodySize < ppBody * 0.3 &&
            c.close < c.open && bodySize > ppBody * 0.3 &&
            c.close < (pp.open + pp.close) / 2) {
            patterns.push({ name: 'Evening Star', type: 'SELL', detail: 'Strong 3-candle bearish reversal pattern' });
        }
    }

    return patterns;
};
