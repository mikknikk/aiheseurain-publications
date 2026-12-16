# Julkaisurepositorio

Julkaisurepositorio (`mikknikk/aiheseurain-publications`) sisältää Aiheseurain-järjestelmän julkaistut RSS-syötteet ja muut julkaisut.

Syötteet tallennetaan polkuun `/feeds/<topic_id>/<task_type_id>.xml`.

## RSS-syötteen pohja

```xml
<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/">
  <channel>
    <title>Aiheseurain: ________-uutiset</title>
    <link>https://mikknikk.github.io/aiheseurain/</link>
    <description>Aiheseurain: ________-uutisraporttien RSS-syöte</description>
    <language>fi</language>
  </channel>
</rss>
```

## Muut repositoriot

- Aiheseurain-repositorio: `mikknikk/aiheseurain`.
- Inbox-repositorio: `mikknikk/aiheseurain-inbox`.
- Arkistorepositorio: `mikknikk/aiheseurain-archive`.
