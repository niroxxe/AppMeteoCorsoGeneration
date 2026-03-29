# Third-Party Notices

Inventario minimo delle dipendenze Python rilevate nel progetto e delle relative licenze, verificato nell'ambiente locale il 2026-03-28.

| Pacchetto | Versione | Licenza | Note di conformita |
| --- | --- | --- | --- |
| requests | 2.32.5 | Apache-2.0 | Consente uso commerciale. Conservare notice e testo di licenza nelle distribuzioni richieste dal processo di rilascio. |
| urllib3 | 2.6.3 | MIT | Consente uso commerciale. Mantenere il testo di licenza dove richiesto dalla distribuzione. |
| certifi | 2026.2.25 | MPL-2.0 | Consente uso commerciale. Se vengono modificati file coperti da MPL, vanno rese disponibili le modifiche ai file stessi secondo MPL-2.0. |
| charset-normalizer | 3.4.6 | MIT | Consente uso commerciale. |
| idna | 3.11 | BSD-3-Clause | Consente uso commerciale. Mantenere copyright e disclaimer richiesti dalla licenza. |

## Note operative

- Non sono state trovate chiavi API hardcoded nei file applicativi del progetto.
- La chiave API viene ora cercata prima nella variabile d'ambiente `WEATHERAPI_KEY` e, in CLI, richiesta con input non visibile.
- I messaggi di errore mostrati all'utente non includono piu il dettaglio grezzo delle eccezioni HTTP o di rete, per evitare la fuoriuscita della chiave API tramite URL o query string.