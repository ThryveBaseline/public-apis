#!/bin/bash
RAW=$1; F="bash $(dirname $0)/fetch.sh $RAW"   # as run on 2026-12-24, with the folder now an argument; G=https://raw.githubusercontent.com
$F flusight target-hospital-admissions.csv $G/cdcepi/FluSight-forecast-hub/main/target-data/target-hospital-admissions.csv
$F covidhub covid-hospital-admissions.csv $G/CDCgov/covid19-forecast-hub/main/target-data/covid-hospital-admissions.csv
$F rki_are ARE-Konsultationsinzidenz.tsv $G/robert-koch-institut/ARE-Konsultationsinzidenz/main/ARE-Konsultationsinzidenz.tsv
$F rki_flu IfSG_Influenzafaelle.tsv $G/robert-koch-institut/Influenzafaelle_in_Deutschland/main/IfSG_Influenzafaelle.tsv
$F rki_rsv IfSG_RSVfaelle.tsv $G/robert-koch-institut/Respiratorische_Synzytialvirusfaelle_in_Deutschland/main/IfSG_RSVfaelle.tsv
$F rki_covid7 COVID-19-Faelle_7-Tage-Inzidenz_Bundeslaender.csv $G/robert-koch-institut/COVID-19_7-Tage-Inzidenz_in_Deutschland/main/COVID-19-Faelle_7-Tage-Inzidenz_Bundeslaender.csv
$F rki_grippeweb GrippeWeb_Daten_des_Wochenberichts.tsv $G/robert-koch-institut/GrippeWeb_Daten_des_Wochenberichts/main/GrippeWeb_Daten_des_Wochenberichts.tsv
$F rki_amelag amelag_einzelstandorte.tsv $G/robert-koch-institut/Abwassersurveillance_AMELAG/main/amelag_einzelstandorte.tsv
$F respicast_ili latest-ILI_incidence.csv $G/european-modelling-hubs/RespiCast-SyndromicIndicators/main/target-data/latest-ILI_incidence.csv
$F respicast_ari latest-ARI_incidence.csv $G/european-modelling-hubs/RespiCast-SyndromicIndicators/main/target-data/latest-ARI_incidence.csv
$F respicast_cov latest-hospital_admissions.csv $G/european-modelling-hubs/RespiCast-Covid19/main/target-data/latest-hospital_admissions.csv
$F fx daily.csv $G/datasets/exchange-rates/main/data/daily.csv
$F my_blood donations_state.csv $G/MoH-Malaysia/data-darah-public/main/donations_state.csv
$F ghcn_meta ghcnd-stations.txt https://noaa-ghcn-pds.s3.amazonaws.com/ghcnd-stations.txt
$F packagist_meta popular.json "https://packagist.org/explore/popular.json?per_page=100"
for y in 2023 2024 2025 2026; do for m in 08 09 10 11; do
  $F cabi $y$m.zip https://s3.amazonaws.com/capitalbikeshare-data/$y$m-capitalbikeshare-tripdata.zip
done; done
echo done >> $RAW/FETCH.tsv
