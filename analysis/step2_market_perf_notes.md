# Step 2 - Market performance across regions and Vietnamese sectors (pre-investment, to 30/09/2026)

Script: `scripts/step2_market_perf.py` (run from the `other` folder:
`uv run --no-project --with pandas --with numpy --with requests --with matplotlib python scripts/step2_market_perf.py`).
Outputs: `analysis/step2_regions_2026.csv`, `analysis/step2_sectors_2026.csv`, `final/fig/fig0_market_perf.png`.
Data downloaded 05/12/2026; only closes dated on or before 30/09/2026 are used (investment date 01/10/2026).

## Sources
- VN-Index, VN30, HOSE sector indices (VNFIN, VNREAL, VNIT, VNCONS, VNHEAL, VNENE, VNMAT, VNIND, VNCOND, VNUTI) and the 200 stock prices: VNDirect dchart API,
  `https://dchart-api.vndirect.com.vn/dchart/history?resolution=D&symbol=<SYMBOL>&from=1685577600&to=1790812800`
- Foreign indices, ETFs and FX rates: Yahoo Finance chart API,
  `https://query1.finance.yahoo.com/v8/finance/chart/<TICKER>?period1=1685577600&period2=1790812800&interval=1d`
  Tickers: ^GSPC, ^N225, ^HSI, 000001.SS, ^KS11, ^TWII, ^BSESN, ^STI, ^KLSE, ^JKSE, THD, EEM, VNM; FX: VND=X, JPY=X, HKD=X, CNY=X, KRW=X, TWD=X, INR=X, SGD=X, MYR=X, IDR=X.
- Sector membership (ICB level 3) of the top-200 HOSE universe: `analysis/top200_screen_v4.csv` (columns code, Sector). Macro-factor mapping as in `scripts/v4_select.py`.

## Windows (last close on or before each date)
| Measure | Start | End |
|---|---|---|
| 1Y return | 30/09/2025 | 30/09/2026 |
| YTD 2026 | 31/12/2025 | 30/09/2026 |
| 3Y statistics | 29/09/2023 (last close <= 30/09/2023) | 30/09/2026 (746 HOSE daily returns) |

## Method
- 1Y and YTD: simple price change P_end / P_start - 1 (price indices, dividends excluded).
- 3Y annualised return, arithmetic = (1 + mean daily return)^252 - 1 (same convention as `step2_sector.py` and the Step 3 inputs); 3Y CAGR = (P_end/P_start)^(1/years) - 1 is also given.
- Annualised sigma = std(daily return) x sqrt(252), 3Y window.
- Sharpe-like = (3Y arithmetic return - 4.55%) / sigma. Rf 4.55% is the project's VND risk-free rate, applied to every market in its local currency, so for non-VND markets it is only indicative; `Return/sigma (3Y)` (no Rf) is given for a currency-neutral comparison.
- 1Y return in USD = (1 + local 1Y) x FX(30/09/2025) / FX(30/09/2026) - 1, FX quoted as local currency per USD (Yahoo).
- Vietnam sectors: (i) official HOSE sector indices (cap-weighted); (ii) equal-weight, daily-rebalanced baskets of the top-200 HOSE stocks for each ICB level-3 sector (prices forward-filled on suspended days; stocks listed after the start enter when they start trading). Baskets are needed because HOSE indices do not isolate steel, retail, electricity or ports.
- Macro-factor sectors: Industrial Metals and Construction & Materials (public investment), General Retailers (consumption), Electricity (industrial output / power demand) - stocks chosen HPG, BMP, MWG, NT2; Industrial Transportation (exports & FDI, ports & logistics) considered, not picked (GMD shown as reference).

## Table A - Regions (local currency unless stated)
| Market | Index / ticker | Ccy | 1Y % | 1Y USD % | YTD % | 3Y ann. % | 3Y CAGR % | 3Y sigma % | Sharpe-like |
|---|---|---|---|---|---|---|---|---|---|
| Vietnam | VN-Index | VND | 6.4 | 8.4 | -0.9 | 17.5 | 15.3 | 18.6 | 0.70 |
| Vietnam | VN30 | VND | 2.3 | 4.2 | -6.1 | 20.3 | 17.8 | 19.2 | 0.82 |
| United States | S&P 500 | USD | 14.4 | 14.4 | 11.8 | 22.8 | 21.3 | 15.0 | 1.21 |
| Japan | Nikkei 225 | JPY | 48.6 | 39.6 | 32.6 | 33.6 | 27.9 | 26.1 | 1.11 |
| Hong Kong | Hang Seng | HKD | -8.3 | -9.1 | -4.0 | 14.8 | 11.4 | 23.2 | 0.44 |
| China | Shanghai Composite | CNY | -1.0 | 5.1 | -3.2 | 9.0 | 7.3 | 16.2 | 0.28 |
| South Korea | KOSPI | KRW | 99.7 | 106.5 | 62.3 | 51.6 | 40.4 | 35.4 | 1.33 |
| Taiwan | TAIEX | TWD | 85.7 | 77.4 | 65.5 | 49.4 | 43.0 | 23.9 | 1.87 |
| India | BSE Sensex | INR | -9.7 | -16.4 | -15.0 | 4.3 | 3.3 | 13.3 | -0.02 |
| Singapore | Straits Times | SGD | 32.0 | 33.3 | 22.2 | 21.8 | 20.8 | 11.9 | 1.45 |
| Malaysia | FTSE Bursa KLCI | MYR | 2.4 | 5.6 | -1.7 | 5.8 | 5.1 | 10.3 | 0.12 |
| Indonesia | Jakarta Composite | IDR | -24.7 | -29.8 | -29.8 | -2.7 | -4.4 | 19.7 | -0.37 |
| Thailand (proxy) | THD ETF | USD | 19.7 | 19.7 | 18.2 | 6.7 | 4.1 | 22.1 | 0.10 |
| Emerging markets (proxy) | EEM ETF | USD | 25.1 | 25.1 | 22.1 | 23.3 | 20.7 | 20.1 | 0.93 |
| Vietnam (USD) | VNM ETF | USD | -5.0 | -5.0 | -11.2 | 11.5 | 7.8 | 25.8 | 0.27 |

## Table B - Vietnam sectors (VND)
| Sector | Basis | Macro factor | Chosen | 1Y % | YTD % | 3Y ann. % | 3Y sigma % | Sharpe-like |
|---|---|---|---|---|---|---|---|---|
| VN-Index | index | - | - | 6.4 | -0.9 | 17.5 | 18.6 | 0.70 |
| Industrial Metals (steel) | EW, 3 stocks | Public investment | HPG | -30.8 | -20.5 | -2.1 | 29.2 | -0.23 |
| Construction & Materials | EW, 12 stocks | Public investment | BMP | -15.0 | -12.7 | 11.2 | 19.7 | 0.33 |
| General Retailers | EW, 9 stocks | Consumption | MWG | 12.3 | 1.6 | 13.3 | 19.3 | 0.46 |
| Electricity | EW, 13 stocks | Power demand | NT2 | -4.1 | -1.7 | 8.1 | 11.7 | 0.30 |
| Industrial Transportation (ports) | EW, 15 stocks | Exports & FDI | considered | -2.2 | 1.6 | 12.6 | 17.3 | 0.46 |
| Materials | HOSE VNMAT | Public investment | HPG | -22.8 | -15.4 | 1.8 | 23.5 | -0.12 |
| Industrials | HOSE VNIND | Public inv. / exports | BMP | -17.2 | -17.6 | 6.9 | 22.4 | 0.11 |
| Consumer discretionary | HOSE VNCOND | Consumption | MWG | -13.3 | -22.2 | 7.5 | 25.1 | 0.12 |
| Utilities | HOSE VNUTI | Power demand | NT2 | 10.1 | 2.5 | 5.6 | 20.6 | 0.05 |
| Best other sectors (1Y) | EW | - | - | Oil & Gas 47.0; Autos 11.4; Beverages 11.0 | | | | |
| Best other HOSE indices (1Y) | HOSE | - | - | VNREAL 63.1; VNENE 48.2 | | | | |
| Chosen stocks | stock | - | - | HPG -19.8; BMP 9.7; MWG -5.4; NT2 -2.4 (GMD 18.4) | | | | |

Full detail (all 22 EW baskets, 12 HOSE indices, CAGR, dates) in `analysis/step2_sectors_2026.csv`.

## Caveats
- Price indices only (no dividends); Yahoo index series and dchart series are price returns. dchart stock prices appear adjusted for corporate actions (a scan of all 200 stocks found no daily move beyond -16%/+25% in the window), but this is not documented by VNDirect.
- Local-currency returns are not directly comparable across markets; use the USD column for a common-currency view. VND moved little (26,425 -> 25,959 VND/USD, a slight VND appreciation), so VN-Index USD return (8.4%) is close to VND.
- SET (Thailand) and PSEi are not served by the Yahoo chart API (only one data point returned) and stooq requires JavaScript, so Thailand uses the iShares MSCI Thailand ETF (THD, USD) and MSCI EM uses the EEM ETF (USD). VNM ETF (USD) is added as the foreign-investor view of Vietnam; it differs from the VN-Index because of index composition, FX, fees and foreign-ownership limits.
- Trading-day counts differ across markets; 252 is used for all.
- The top-200 universe is the 2026 screen, so EW baskets carry mild survivorship / look-back bias over 3Y (a few stocks lack full 3Y history; counts in the CSV). The steel basket has only 3 stocks (HPG, HSG, NKG).
- Cap-weighted and equal-weight views can disagree sharply: HOSE real estate (VNREAL, dominated by Vingroup names) +63.1% vs EW real-estate basket -31.5%; VNCOND -13.3% vs EW retail +12.3%; VNUTI +10.1% (includes gas) vs EW electricity -4.1%. Report both when citing.
- Sharpe-like ratios for foreign markets use the VND Rf, so they are indicative only.

## (a) Paragraph for the report, Step 2 (121 words)
Table 2a compares markets over the year to 30/09/2026, the last close before our investment date. The VN-Index rose 6.4% in VND (8.4% in USD): ahead of China, Hong Kong, India and Indonesia, but well behind Korea (+99.7%), Taiwan (+85.7%) and the S&P 500 (+14.4%). Over three years it returned 17.5% a year with 18.6% volatility (Sharpe 0.70). Table 2b shows that our chosen sectors mostly lagged: retail was the only equal-weight basket above the index (+12.3%), while electricity (−4.1%), construction materials (−15.0%) and steel (−30.8%) fell, as did ports (−2.2%). Past momentum therefore does not explain our choice; it rests on forward-looking macro drivers (public investment, consumption, power demand), and steel and construction are contrarian positions after a weak year.

## (b) Tóm tắt tiếng Việt
- 12 tháng tới 30/09/2026, VN-Index tăng 6,4% (VND; 8,4% tính theo USD): hơn Trung Quốc, Hồng Kông, Ấn Độ, Indonesia nhưng kém xa Hàn Quốc (+99,7%), Đài Loan (+85,7%), S&P 500 (+14,4%).
- 3 năm: VN-Index lợi suất 17,5%/năm, độ lệch chuẩn 18,6%, Sharpe 0,70 (Rf 4,55%).
- Ngành được chọn phần lớn kém chỉ số: bán lẻ +12,3% (duy nhất vượt VN-Index), điện −4,1%, VLXD −15,0%, thép −30,8%; cảng/logistics −2,2%.
- Vì vậy lựa chọn ngành dựa trên yếu tố vĩ mô hướng tới tương lai (đầu tư công, tiêu dùng, nhu cầu điện), không dựa trên đà tăng giá quá khứ; thép và VLXD là vị thế ngược xu hướng.
