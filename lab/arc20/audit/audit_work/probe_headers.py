"""structure only: header line of each raw text file (no data row is printed)"""
import os, sys, csv, zipfile, io
RAW = sys.argv[1]
single = ["flusight/target-hospital-admissions.csv", "covidhub/covid-hospital-admissions.csv", "rki_are/ARE-Konsultationsinzidenz.tsv", "rki_flu/IfSG_Influenzafaelle.tsv",
          "rki_rsv/IfSG_RSVfaelle.tsv", "rki_covid7/COVID-19-Faelle_7-Tage-Inzidenz_Bundeslaender.csv", "rki_amelag/amelag_einzelstandorte.tsv", "respicast_ili/latest-ILI_incidence.csv",
          "respicast_ari/latest-ARI_incidence.csv", "respicast_cov/latest-hospital_admissions.csv", "fx/daily.csv", "my_blood/donations_state.csv", "jobs/job_postings_by_sector_US.csv",
          "jobs/state_job_postings_us.csv", "jobs_country/aggregate_job_postings_US.csv", "ghcn/AE000041196.csv"]
for s in single:
    with open(os.path.join(RAW, s), newline="", encoding="utf-8-sig", errors="replace") as f:
        print(s, "::", repr(f.readline().rstrip("\n")))
