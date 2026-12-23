# Online retail sales analysis

I wanted to know which products earn the most for a UK online gift shop, how its sales move over the year, and who buys from outside the UK.

![Dashboard](dashboard.png)

## What I found
- Products brought in about £9.86M from 19,693 orders, between 1 Dec 2010 and 9 Dec 2011.
- Sales start climbing in September and reach £1.44M in November. December looks low only because I have 9 days of it.
- The Regency Cakestand earns about £170k. The next product is far behind at about £99k.
- 85% of the money comes from the UK. Outside it, the Netherlands and EIRE buy the most.

## How to run it
    pip install pandas matplotlib
    python sales_analysis.py

## How I did it
| Step | What I did | Why | Rows left |
|---|---|---|---|
| 1 | Loaded the CSV, keeping invoice and product codes as text | Codes like `C536379` or `85123A` have letters in them | 541,909 |
| 2 | Ran `drop_duplicates()` | A line recorded twice gets counted twice | 536,641 |
| 3 | Dropped cancellation invoices and rows with zero or negative quantity or price | They aren't sales | 524,878 |
| 4 | Kept product codes that start with 5 digits | Postage and bank charges aren't products | 522,504 |
| 5 | Removed sales that were later cancelled in full | Some huge orders were cancelled, and they would have looked like best sellers | 519,795 |
| 6 | Calculated `Revenue = Quantity * UnitPrice` | The data has no revenue column | |
| 7 | Used `groupby` on month, product and country | One for each question | |
| 8 | Drew the charts with matplotlib | A client can read it in one picture | |

## Limits
- I haven't subtracted partial returns, so revenue is a bit higher than the true net figure.
- Rows without a customer ID are still in, so I couldn't match their cancellations.

## Data
[UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail), CC BY 4.0.
