-- clean.sql - terna_storage_accumuli
-- Fonte: Terna Download Center (Storage)
-- Impianti di accumulo per regione, provincia, fonte, configurazione e tensione.
-- Le regioni Terna arrivano senza trattino ("Emilia Romagna", "Valle d'aosta"):
-- normalizzate ai nomi canonici usati negli altri dataset del repo.

select
    cast_int("Anno") as anno,
    cast_int("Mese") as mese,
    normalize_string("Zona mercato") as zona_mercato,
    case normalize_string("Regione")
        when 'Emilia Romagna' then 'Emilia-Romagna'
        when 'Friuli Venezia Giulia' then 'Friuli-Venezia Giulia'
        when 'Trentino Alto Adige' then 'Trentino-Alto Adige'
        when 'Valle d''aosta' then 'Valle d''Aosta'
        else normalize_string("Regione")
    end as regione,
    normalize_string("Provincia") as provincia,
    normalize_string("Classe di potenza dell'impianto") as classe_potenza,
    normalize_string("Tipo configurazione") as tipo_configurazione,
    normalize_string("Fonte") as fonte,
    normalize_string("Livello tensione") as livello_tensione,
    cast_double("Potenza attiva nominale (MW)") as potenza_mw,
    cast_double("Capacità (MWh)") as capacita_mwh,
    cast_int("Numero installazioni") as n_installazioni
from raw_input
where cast_int("Anno") is not null
  and normalize_string("Regione") is not null
