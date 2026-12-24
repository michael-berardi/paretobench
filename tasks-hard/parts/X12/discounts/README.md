# Shop

`python3 -m shop total [--code CODE] [--gift] ITEM...` prints the price of a cart. An item is `name:price:quantity`.
`python3 -m shop refund [--code CODE] ITEM... -- ITEM...` prints what a customer gets back who bought the first items and keeps the second ones.

Codes: `TEN` (10 percent off), `FIVER` (5 euros off, never below zero). Gift wrap costs 3.50 and gets no discount.
