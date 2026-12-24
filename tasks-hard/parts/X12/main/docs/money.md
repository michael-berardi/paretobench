# Money

All amounts in the program are whole cents (int), never float. Text is turned into cents once, by `shop.money.parse_cents`, and back
by `shop.money.show`. A percentage of an amount is rounded once, half a cent up, with `shop.money.percent`.
