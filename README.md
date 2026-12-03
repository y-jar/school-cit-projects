# school-cit-projects

Archive of my Computer Information Technology coursework and projects,
organized by semester and presented as a small static site.

- Site: https://y-jar.github.io/school-cit-projects/
- Portfolio: https://github.com/y-jar/webjar

## Course index

| Term | Course | Folder |
| --- | --- | --- |
| Spring 2024 | CIT 120: Computational Thinking | `spring-2024/cit-120-computational-thinking/` |
| Summer 2024 | CIT 149: Java I | `summer-2024/cit-149-java-i/` |
| Fall 2024 | CIT 143: C# I (first attempt) | `fall-2024/cit-143-csharp-i/` |
| Fall 2024 | CIT 155: Web Page Development | `fall-2024/cit-155-web-page-development/` |
| Spring 2025 | CIT 143: C# I | `spring-2025/cit-143-csharp-i/` |
| Spring 2025 | CIT 160: Intro to Networking Concepts | not archived (no own work kept) |
| Spring 2025 | PSY 110: General Psychology | `spring-2025/psychology/` |
| Fall 2025 | CIT 144: Python I | `fall-2025/cit-144-python-i/` |
| Fall 2025 | CIT 170: Database Design Fundamentals | `fall-2025/database-design/` |
| Spring 2026 | CIT 243: C# II | `spring-2026/cit-243-csharp-ii/` and `spring-2026/mediavault-csharp/` |
| Spring 2026 | CIT 253: Data Driven Web Pages | `spring-2026/cit-253-ddwp/` and `jar-of-books/` |
| Fall 2026 | CIT 227: Intro to UNIX/Linux Administration | not archived (course-provided material only so far) |
| Fall 2026 | CIT 244: Python II | `fall-2026/cit-244-python-ii/` |
| Fall 2026 | CIT 291: CIT Capstone | `fall-2026/cit-291-capstone/` |

Several gen-ed courses (CIT 105, ENG 101, HIS 101, MAT 126, GEO 152, SCI
110, CIT 111, CIT 180) kept no local artifacts, so they have no folders.
`templates/` holds my personal documentation templates.

## Layout

| Path | Contents |
| --- | --- |
| `index.html`, `pages/` | The static site that presents everything |
| `assets/` | Monocraft fonts (OFL), CSS, and the particle script |
| `templates/` | My documentation templates (program headers, test docs) |
| `jar-of-books/` | CIT 253 final storefront, merged from y-jar/final-project-jar-of-books with history |
| `spring-2024/` to `fall-2026/` | Coursework folders per the course index above |

## Content policy

Only my own work is archived. Textbook PDFs, lecture videos, LMS page
snapshots, course handouts, quiz dumps, grade feedback, instructor demo
files, Microsoft's sample database, empty placeholder and scratch files,
duplicate submission zips, large screen recordings, and the repeated
textbook case study video stayed in my local backup and are not committed
here. Em dashes were normalized across text files.

## Histories

`jar-of-books/` and everything under `fall-2026/cit-244-python-ii/` were
merged with `git subtree`, so their original commit histories are preserved
inside this repository.

## Serving locally

Any static file server works, for example:

```console
python3 -m http.server
```
