# Delta-Hedging a Short Call

**Live app:** https://delta-hedging.streamlit.app

A trader sells a call and hedges it with the stock. How often should they rebalance, and what risk is left?

## The trade

- Short 1-year at-the-money calls on 10,000 shares at $100, priced at 20% volatility and a 2% rate. Premium received: about $89,000.
- The hedge starts with the purchase of about 5,800 shares (delta 0.58) and is followed for 21 trading days.
- Each order costs 0.1% of its value.

## Recommendation

**Rebalance daily.** Over 1,000 simulated months:

| Rebalancing | Average P&L | Risk (standard deviation) | Risk removed |
|---|---|---|---|
| Daily | -$995 | $1,005 | 97% |
| Every 5 days | -$739 | $2,291 | 93% |
| No hedge | -$67 | $33,991 | |

- **Weekly hedging costs about $260 less per month on average, but more than doubles the risk.** The saving comes mostly from trading fees (about $760 against $990).
- **The average P&L of the hedged strategies is negative because of fees.** Without them it would be close to zero, since the option is sold at its fair price.

**Hedging protects against direction, not against volatility.** If the stock moves at 30% volatility while the call was sold at 20%, daily hedging still loses about $5,200 per month on average. The trader is short gamma: the time value earned each day no longer pays for the size of the moves.

## Does it hold at other volatility levels?

Here the calls are priced at the same volatility as the stock. Standard deviation over 1,000 months:

| Volatility | Daily | Every 5 days | No hedge | Risk removed (daily) |
|---|---|---|---|---|
| 10% | $526 | $1,160 | $17,522 | 97% |
| 20% | $1,005 | $2,291 | $33,991 | 97% |
| 40% | $1,931 | $4,482 | $70,555 | 97% |

The remaining risk grows with volatility, but the share removed stays the same. Before fees, the average P&L of the hedged strategies is within $50 of zero in all three cases.

## Where the P&L comes from

Month 10 in the app, rebalanced daily, from day 1 to day 21:

| Delta | Gamma | Time (theta) | Interest | Fees | Unexplained | Total |
|---|---|---|---|---|---|---|
| $0 | -$3,012 | +$4,158 | -$839 | -$425 | -$16 | **-$134** |

The trader earns about $200 a day as the calls lose time value, and pays it back when the stock moves. On the worst day the stock fell by $2.43 and gamma alone cost $590. With the $579 fee on the first share purchase, the month ends at -$713.

One month proves nothing: in month 10, hedging every 5 days does better (+$260). In month 631, it loses $13,580 against $2,795 for daily hedging.

## How it works

1. **Pricing:** Black-Scholes gives the price and delta of the call.
2. **Market:** daily stock prices follow a geometric Brownian motion.
3. **Cash account:** it receives the premium, pays for shares and fees, and earns or pays 2% interest every day.
4. **Daily P&L:** cash + value of the shares - value of the calls sold.
5. **Rebalancing:** on hedging days, the number of shares is reset to the new delta.
6. **Greeks:** delta, gamma and vega are shown for every day.
7. **P&L explained:** each day is split into delta, gamma, time, interest and fees, using the position of the day before. What is left is shown as "Unexplained".
8. **Monte Carlo:** the three strategies face the same 1,000 simulated months, so the difference comes from the strategy, not from luck.

## Limits

- Prices are simulated, with constant volatility and no overnight jumps. Real markets have both, and jumps hurt a short gamma position.
- The hedge covers delta only. Gamma and vega would require trading other options.
- The final sale of the shares is not charged a fee.
- Fractional shares are allowed.
- The same rate applies to borrowing and lending.

**Next step:** replay the strategy on real stock prices instead of simulated ones.

## Run it locally

```
pip install -r requirements.txt
streamlit run app.py
```

---

*Model and web page by Matthieu, with the help of an AI assistant. README written by an AI assistant.*
