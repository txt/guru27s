# Northwind, shortened

Microsoft's Northwind sample database, as 11 csv files, taken from
<https://github.com/neo4j-contrib/northwind-neo4j> (`data/`) and then
changed for `src/qry`:

- Commas inside a cell are removed (the source did not quote them), so a
  plain split on "," reads every file.
- Tables and columns have short names. A table's own key is `id`; a
  column that points at another table is named after that table.

| file | was | columns |
|---|---|---|
| cat | categories | id name about pic |
| cust | customers | id name contact title address city region zip country phone fax |
| emp | employees | id last first title mr born hired address city region zip country phone ext photo notes boss path |
| empterr | employee-territories | emp terr |
| item | order-details | ord prod price qty off |
| ord | orders | id cust emp date due sent ship freight name address city region zip country |
| prod | products | id name sup cat unit price stock onorder reorder gone |
| reg | regions | id name |
| ship | shippers | id name phone |
| sup | suppliers | id name contact title address city region zip country phone fax web |
| terr | territories | id name reg |

Missing values are the text `NULL`.
