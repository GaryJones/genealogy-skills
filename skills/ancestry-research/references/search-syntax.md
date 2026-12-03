# Ancestry search URL syntax

The base URL is `/search/collections/<id>/?<params>&count=50&pg=<n>`. `anc.q(coll, params, pages)` adds `count` and `pg` for you. Results come back as table rows, at most 50 a page.

## Names
| Want | Params |
|---|---|
| Exact first and last name | `name=Mary_Smith&name_x=1_1` |
| Exact surname, any first name | `name=_Smith&name_x=_1` |
| Exact first name, surname as given (ranked) | `name=Mary_Smith&name_x=_1` |
| Initials as indexed (e.g. "Edith M") | `name=Edith%20M_Hartwell&name_x=_1` |
| Mother's maiden name (births) | `mother=_Barnes&mother_x=_1` |
| Spouse (marriages) | `spouse=_Wood&spouse_x=_1` or `spouse=Doris&spouse_x=_1` |

The `mother=` and `spouse=` filters rank rather than filter: other names can still appear further down. Check the rows, and for births confirm each hit with `anc.mmn(id)`.

## Dates and places
| Want | Params |
|---|---|
| Birth in a year | `birth=1901&birth_x=0-0-0` |
| Birth ±N years | `birth=1901&birth_x=2-0-0` (±2) |
| Exact birth date (1939 Register, deaths from 1969) | `birth=1900-1-2&birth_x=0-0-0` |
| Death or marriage year | `death=1974&death_x=0-0-0`, `marriage=1926&marriage_x=1-0-0` |
| Year plus place (narrows by district) | `marriage=1930_St%20Albans&marriage_x=15-0-0` |

- A range written as `birth=1954-1975` is ignored; use a centre year plus `_x=N-0-0`.
- `keyword=` and `residence=` are ignored in the GRO indexes, the censuses and the 1939 Register. Filter rows in JS by the district text instead.
- A district in the date param (`1930_Barnet`) does narrow GRO searches. It's the most useful trick for "all Hartwell marriages in St Albans, 1915–45".

## Reading rows
Rows come back as `Name|date|district|county|spouse or household #recordId`.

- Columns differ by collection:
  - the 1939 Register gives birth date, county and household names;
  - the 1921 census gives birth year, birthplace, relationship and household.
- In censuses, the place column is often the **residence**, not the birthplace. Open the record (`anc.text`) before relying on it.
- Counties in GRO rows can be odd (e.g. "St Albans | Buckinghamshire"), because they're inherited from the registration district's history. Trust the district, not the county.

## Useful patterns
```js
// Births of a couple's children: surname + mother's maiden name, ±10 years, then confirm
anc.bg('kids', async () => {
  const rows = await anc.q('8782', 'name=_Turner&name_x=_1&mother=_Hartwell&mother_x=_1&birth=1935_St%20Albans&birth_x=10-0-0', 3);
  const out = [];
  for (const r of rows.filter(r => /Albans|Hatfield|Hertford/.test(r)))
    if (/Hartwell/i.test(await anc.mmn(r.split('#')[1]))) out.push(r);
  return out;
});

// Someone in the 1939 Register by exact date of birth (married name unknown)
await anc.q('61596', 'name=Edith&name_x=_1&birth=1902-3-4&birth_x=0-0-0', 3)

// Deaths by exact date of birth (any surname)
await anc.q('7579', 'birth=1906-5-6&birth_x=0-0-0&name=_Turner&name_x=_1')
```
- **Exact-date searches** are the quickest way to find a woman's married name: look up the 1939 Register by her birth date, then check the death index by the same date.
- **1939 Register annotations:** later surnames (often a girl's married name) are written on the register image. Open the image from the record page.
