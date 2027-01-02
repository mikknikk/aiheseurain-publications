# Julkaisurepositorio

Julkaisurepositorio (`mikknikk/aiheseurain-publications`) sisältää Aiheseurain-järjestelmän julkaistut RSS-syötteet ja niiden indeksin.

## Syötetyypit ja polut

Aiheen ja tehtävätyypin koontisyöte sijaitsee polussa:

```text
feeds/<topic_id>/<task_type_id>.xml
```

Koontisyötteen jokainen seurannan julkaisu sisältää RSS-kategorian `domain="monitor"`, jonka arvo on pysyvä `monitor_id`.

Julkaisurepositorion `.github/scripts/generate_feeds.py` muodostaa koontisyötteistä monitorikohtaiset syötteet:

```text
feeds/monitors/<monitor_id>/feed.xml
```

Syöteindeksi `feeds/index.json` on generointiskriptin tuottama JSON-tiedosto (versio 2). Se sisältää aiheen, tehtävätyypin, monitor-tunnisteen ja syötetiedoston suhteellisen polun. Indeksiin säilytetään myös monitorin luonnissa alustetut tyhjät syötteet, kunnes niihin julkaistaan ensimmäinen raportti.

## Julkaiseminen ja deploy

Inboxin käsittelyworkflow lisää uuden RSS-itemin koontisyötteeseen. Julkaisurepositorion deploy-workflow normalisoi raporttiotsikot, generoi monitorikohtaiset syötteet ja `feeds/index.json`-indeksin sekä julkaisee syötteet palvelimelle. Syötehakemisto voidaan deployata erilliseen yksityiseen palvelinhakemistoon, kun palvelimen yksityisen syötedatan käyttöönotto on merkitty valmiiksi.

Sama julkaisu voi näkyä koontisyötteessä ja oman monitorinsa syötteessä. Monitorikohtainen syöte erottaa rinnakkaiset seurannat ja säilyttää niiden oman julkaisunäkymän.

## RSS-syötteen perusrakenne

Syötteet ovat RSS 2.0 -muotoisia. Julkaisuissa käytetään muun muassa pysyvää GUID-tunnistetta, julkaisuaikaa ja monitor-kategoriaa.

## Muut repositoriot

- Aiheseurain: [mikknikk/aiheseurain](https://github.com/mikknikk/aiheseurain).
- Inbox: [mikknikk/aiheseurain-inbox](https://github.com/mikknikk/aiheseurain-inbox).
- Arkisto: [mikknikk/aiheseurain-archive](https://github.com/mikknikk/aiheseurain-archive).
