# school-cit-projects

Archive of my Computer Information Technology coursework and projects,
organized by semester and presented as a small static site.

- Site: https://y-jar.github.io/school-cit-projects/
- Portfolio: https://github.com/y-jar/webjar

## Layout

| Path | Contents |
| --- | --- |
| `index.html`, `pages/` | The static site that presents everything |
| `assets/` | Monocraft fonts (OFL), CSS, and the particle script |
| `jar-of-books/` | CIT 253 final storefront, merged from y-jar/final-project-jar-of-books with history |
| `spring-2025/psychology/` | Written psychology coursework |
| `fall-2025/database-design/` | Access databases, ERDs, and the Database for Parts project |
| `spring-2026/cit-253-ddwp/` | DDWP packet, ERD, and final deliverables |
| `spring-2026/mediavault-csharp/` | MediaVault, a C# and Avalonia desktop app |
| `fall-2026/cit-244-python-ii/` | Weekly Python repos plus the Tier List App final, each merged with history |
| `fall-2026/cit-291-capstone/` | Capstone plan, schedule, and weekly deliverables |

## Content policy

Only my own work is archived. Textbook PDFs, lecture videos, LMS page
snapshots, course handouts, Microsoft's sample database, empty placeholder
files, duplicate submission zips, and one 461MB screen recording stayed in
the vault and are not committed here. The networking bin and the CIT 227 and
C# II bins contained only course-provided material, so they have no folders
in this repository.

## Histories

`jar-of-books/` and everything under `fall-2026/cit-244-python-ii/` were
merged with `git subtree`, so their original commit histories are preserved
inside this repository.

## Serving locally

Any static file server works, for example:

```console
python3 -m http.server
```
