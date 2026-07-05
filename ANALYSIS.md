# IonQ (IONQ) Valuation: The Optimistic Case Reaches $19. The Market Pays $49.

*July 5, 2026. Prices and financials pulled from Yahoo Finance on this date. I wrote this as an educational project. Nothing in it is investment advice.*

## Verdict

| | |
|---|---|
| Market price | $49.12 |
| DCF value, optimistic assumptions | $19.31 |
| DCF value, neutral assumptions | $3.20 |
| Scenario band | $6.29 (bear) to $37.36 (bull) |
| Downside implied by the optimistic case | 61% |
| Model rating | Strong sell |

I built a five-year discounted cash flow model for IonQ, tilted the assumptions in the company's favor, and labeled the tilt in the code. The model still values the stock at $19.31 per share, 61% below the market price. An investor buying at $49 is paying for things a five-year cash flow model cannot count: option value on quantum computing at scale, sector momentum, or a payoff horizon past 2031.

## The company

IonQ builds trapped-ion quantum computers. Customers rent computing time through AWS, Azure, and Google Cloud, or buy systems outright. The trapped-ion approach trades speed for quality: slower gates than superconducting rivals, cleaner qubits and all-to-all connectivity.

The financial profile is venture-stage, on public markets. Trailing revenue of $187M. A $2.0B cash pile against $30M of debt. An operating margin of minus 487%. A beta of 3.23. IonQ grew revenue 202% over the past year, with acquisitions contributing part of that, and funds its losses from the balance sheet plus stock issuance.

## Three years of history

Revenue doubled in 2023, doubled again in 2024, and tripled in 2025. Growth is the entire bull story, and the growth is real.

![Historical revenue growth](docs/charts/03_revenue_growth_history.png)

Margins complicate the story. Gross margin fell from about 75% in 2022 to 40% in 2025 as hardware systems, which carry lower margins than cloud access, grew as a share of sales. Operating margin improved from minus 770% to minus 487% over the same period. Losses still run about five times revenue.

![Historical margins](docs/charts/04_margin_history.png)

One accounting trap deserves a flag. Yahoo Finance shows trailing net income of positive $308M and a P/E of 126x. Warrant revaluations produced that profit. Operations lost money in each year on record. I treat the P/E as noise, and the model's KPI scorecard flags it the same way.

![Five-year price history](docs/charts/07_price_history.png)

The price history puts the project in context. IonQ traded near $4 in early 2023, spiked to $82 in late 2025, and sits near $49 now. The dashed line marks the $19.31 the optimistic model supports.

## Model design

The model forecasts five years of revenue, operating profit, and free cash flow, then adds a terminal value. Four design choices matter more than the rest.

- **Margin ramp.** IonQ operates at minus 487%. I ramp the operating margin in a straight line to +18% by Year 5. A single flat margin assumption breaks on a pre-profit company.
- **Exit-multiple terminal value.** Gordon Growth anchors terminal value to Year-5 free cash flow. IonQ's Year-5 FCF has just turned positive in the forecast, so Gordon punishes the company for the timing of its inflection. I value the terminal year at 30x EBITDA instead, the premium end of what mature growth leaders command. The sensitivity grid keeps Gordon for comparison.
- **Dilution.** I grow the share count 8% per year. IonQ's own issuance history runs above that figure, so this input favors the bull case.
- **Disclosed stance.** The code labels its configuration OPTIMISTIC at the top and prints the neutral value of each assumption beside it, so a reader knows which view the numbers encode.

| Assumption | Optimistic (used) | Neutral |
|---|---|---|
| Revenue growth, Y1 to Y5 | 90 / 75 / 60 / 50 / 40% | 80 / 65 / 55 / 45 / 35% |
| Year-5 operating margin | 18% | 10% |
| WACC | 10% | 11% |
| Terminal value | 30x EBITDA | Gordon Growth, 3% |
| Share dilution per year | 8% | 10% |

## The forecast

Revenue compounds from $187M to $2.1B by Year 5.

![Revenue forecast](docs/charts/01_revenue_forecast.png)

Cash tells the harder story. The company burns $287M, $354M, $329M, and $138M across Years 1 through 4, about $1.1B in total, before producing $226M of free cash flow in Year 5. The $2.0B cash pile covers that burn with room to spare. The balance sheet is the strongest single fact in the bull case, and it exists because IonQ sold stock at prices like today's.

![Free cash flow forecast](docs/charts/02_fcf_forecast.png)

The valuation bridge: interim cash flows contribute minus $756M of present value, the terminal value contributes $9.3B, and net cash adds $2.0B. Divide by 548M diluted shares and the model prints $19.31. Note the shape. The five forecast years subtract value; the terminal year supplies all of it, discounted back from 2031.

## Sensitivity

![DCF sensitivity heatmap](docs/charts/05_dcf_sensitivity_heatmap.png)

The grid varies WACC from 7% to 12% and terminal growth from 2% to 5%, using Gordon Growth throughout. All 42 cells land between $4.70 and $17.61. The friendliest corner, a 7% discount rate with 5% perpetual growth, values the stock at about a third of its market price. No defensible input combination reaches $49.

## Peer multiples

Earnings-based multiples fail across the quantum sector because the sector produces no earnings. Price-to-sales is the one ratio with a positive denominator at each company.

| Ticker | Market cap | P/S |
|---|---|---|
| IONQ | $18.3B | 98x |
| RGTI | $6.0B | 595x |
| QBTS | $8.3B | 671x |
| QUBT | $2.0B | 471x |

IonQ trades at the lowest sales multiple among public quantum pure plays, by a factor of five, because it books the most revenue. Relative and absolute value part ways here. IonQ is the cheapest house on a street where a DCF cannot justify any of the prices.

## The expectations inside $49

Run the model backward. Holding the 30x exit multiple and the Year-5 margin fixed, a $49.12 share price requires Year-5 revenue near $5.7B. Reaching $5.7B from $187M means compounding at 98% per year for five consecutive years. IonQ's three recorded growth years came in at 98%, 95%, and 202%. The market price extends the company's best-ever performance through 2031 and pays a premium multiple on the result.

## Limitations

- The margin ramp is a straight line. Real operating leverage arrives in steps, tied to system sales and contract timing.
- Five years may be the wrong window. Most quantum roadmaps place broad commercial advantage in the 2030s, past this model's horizon. A DCF cannot price that tail, and that gap is the honest reason the model disagrees with the market.
- The dilution input sits below IonQ's issuance history. Value per share erodes faster if the company keeps selling stock at the current pace.
- Yahoo Finance data drifts. Statement rows change names between library versions, and trailing figures mix acquisition effects into organic growth.

## Watch list

Check the bull case against three numbers each quarter: remaining performance obligations (last reported at $470M), the gap between reported operating margin and the ramp this model assumes, and the share count.

*Built in Python with yfinance, pandas, and matplotlib. The notebook pulls fresh data on each run, so figures shift with the market.*
