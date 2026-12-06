import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="IFRS Tudástár & Konszolidációs Szimulátor", page_icon="📊", layout="wide")

st.title("📊 IFRS Tudástár, Konszolidációs & Vizsgaszimulátor")
st.markdown(
    "Átfogó IFRS szakmai és gyakorló rendszer: **minden IAS/IFRS standard összefoglalója**, "
    "**teljes konszolidációs kalkulátor (IFRS 3 / IFRS 10)**, **kulcsfontosságú standard-számológépek** "
    "és **komplett BGE / Corvinus típusú vizsgasorok**."
)

def load_standards():
    return pd.read_csv("ifrs_standards.csv", sep=None, engine="python", on_bad_lines="skip")


try:
    df_std = load_standards()
except FileNotFoundError:
    st.error("Hiányzik az `ifrs_standards.csv` fájl a repóból! Hozd létre az adatbázis fájlt is.")
    st.stop()

# ==========================================
# 4 FŐ MODUL (TABS)
# ==========================================
tab1, tab2, tab3, tab4 = st.tabs([
    "📚 1. IFRS & IAS Tudástár",
    "🏢 2. Konszolidációs Kalkulátor (IFRS 3 & 10)",
    "🧮 3. Kulcs IFRS Kalkulátorok (IFRS 16, IAS 36, IFRS 15)",
    "🎓 4. BGE / Corvinus Vizsgaszimulátor"
])

# ------------------------------------------
# TAB 1: IFRS & IAS TUDÁSTÁR
# ------------------------------------------
with tab1:
    st.subheader("📚 Hatályos IAS és IFRS Standardok Összefoglalója")

    c1, c2 = st.columns([1.2, 1])
    kereses = c1.text_input("Keresés standardre, névre vagy kulcsszóra (pl. goodwill, lízing, IAS 36, ECL):")
    kategoriak = sorted(df_std["Kategoria"].unique().tolist())
    valasztott_kat = c2.multiselect("Szűrés témakörre:", options=kategoriak, default=kategoriak)

    szurt_df = df_std[df_std["Kategoria"].isin(valasztott_kat)].copy() if valasztott_kat else df_std.copy()
    if kereses:
        mask = (
            szurt_df["Standard"].str.contains(kereses, case=False, na=False) |
            szurt_df["Nev"].str.contains(kereses, case=False, na=False) |
            szurt_df["Rovid_osszefoglalo"].str.contains(kereses, case=False, na=False) |
            szurt_df["Kulcsszabaly_es_Buktato"].str.contains(kereses, case=False, na=False)
        )
        szurt_df = szurt_df[mask]

    st.info(f"Megjelenített standardek száma: **{len(szurt_df)} db**")

    for _, row in szurt_df.iterrows():
        with st.expander(f"**{row['Standard']} – {row['Nev']}**  |  *({row['Kategoria']})*"):
            st.markdown(f"**📖 Lényegi összefoglaló:** {row['Rovid_osszefoglalo']}")
            st.warning(f"**⚠️ Kulcsszabály és tipikus buktató:** {row['Kulcsszabaly_es_Buktato']}")

# ------------------------------------------
# TAB 2: KONSZOLIDÁCIÓS KALKULÁTOR (IFRS 3 & 10)
# ------------------------------------------
with tab2:
    st.subheader("🏢 Üzleti Kombinációk és Tőkekonszolidáció (IFRS 3 & IFRS 10)")
    st.markdown("Számold ki a **Goodwill / Badwill** értékét, a **Nem ellenőrző részesedést (NCI)** és az **intercompany nyereség kiszűrését**!")

    col_in, col_out = st.columns([1, 1.2])

    with col_in:
        st.markdown("### 1. Akvizíciós paraméterek (M Ft)")
        tulajdoni_hanyad = st.slider("Megszerzett tulajdoni hányad (%):", 51, 100, 80, step=1)
        vetelar_atadott = st.number_input("Átadott ellenérték / Vételár (M Ft):", 0.0, 50000.0, 1200.0, step=50.0)
        tanacsadoi_dij = st.number_input("Akvizíciós tanácsadói/jogi díjak (M Ft):", 0.0, 2000.0, 35.0, step=5.0)

        st.markdown("### 2. Leányvállalat nettó eszközei akvizíciókor")
        leany_sajat_toke_kv = st.number_input("Leányvállalat könyv szerinti saját tőkéje (M Ft):", 0.0, 50000.0, 1000.0, step=50.0)
        fv_felert_eszkoz = st.number_input("Eszközök valós érték többlete / Fair Value adjustment (M Ft):", -5000.0, 10000.0, 200.0, step=20.0)
        fv_hianyzó_kotelezettseg = st.number_input("Akvizíciókor felismert függő kötelezettség (M Ft):", 0.0, 5000.0, 40.0, step=10.0)

        nci_modszer = st.radio(
            "Nem ellenőrző részesedés (NCI) értékelési módszere (IFRS 3.19):",
            ["Arányos módszer (Partial Goodwill)", "Valós érték módszer (Full Goodwill)"]
        )
        if nci_modszer == "Valós érték módszer (Full Goodwill)":
            nci_valos_ertek = st.number_input("NCI akvizíciókori valós értéke (M Ft):", 0.0, 20000.0, 280.0, step=10.0)
        else:
            nci_valos_ertek = 0.0

        st.markdown("### 3. Csoporton belüli (Intercompany) korrekciók")
        ic_keszlet_nyereseg = st.number_input("Csoporton belüli értékesítésből származó nem realizált készletnyereség (M Ft):", 0.0, 5000.0, 30.0, step=5.0)
        ic_irany = st.selectbox("Ügylet iránya:", ["Downstream (Anya adott el a Leánynak)", "Upstream (Leány adott el az Anyának)"])

    with col_out:
        st.markdown("### 📊 Konszolidációs Kalkuláció Eredménye")

        ina_fv = leany_sajat_toke_kv + fv_felert_eszkoz - fv_hianyzó_kotelezettseg
        nci_arany = (100 - tulajdoni_hanyad) / 100.0
        anya_arany = tulajdoni_hanyad / 100.0

        if nci_modszer == "Arányos módszer (Partial Goodwill)":
            nci_ertek = ina_fv * nci_arany
        else:
            nci_ertek = nci_valos_ertek

        goodwill_raw = vetelar_atadott + nci_ertek - ina_fv

        if goodwill_raw >= 0:
            gw_ertek = goodwill_raw
            badwill_nyereseg = 0.0
            gw_cim = "Konszolidációs Goodwill (Eszköz)"
        else:
            gw_ertek = 0.0
            badwill_nyereseg = abs(goodwill_raw)
            gw_cim = "Nyereséges vétel / Badwill (Azonnali P&L nyereség!)"

        m1, m2, m3 = st.columns(3)
        m1.metric("Azonosítható nettó eszközök (FV)", f"{ina_fv:,.1f} M Ft")
        m2.metric("NCI kezdő értéke", f"{nci_ertek:,.1f} M Ft")
        m3.metric(gw_cim, f"{max(gw_ertek, badwill_nyereseg):,.1f} M Ft")

        st.markdown("#### 📝 Lépésről lépésre levezetés:")
        st.write(f"1. **Azonosítható nettó eszközök valós értéke:** {leany_sajat_toke_kv:,.1f} + {fv_felert_eszkoz:,.1f} − {fv_hianyzó_kotelezettseg:,.1f} = **{ina_fv:,.1f} M Ft**")
        st.write(f"2. **Akvizíciós díjak kezelése (IFRS 3.53):** A(z) **{tanacsadoi_dij:,.1f} M Ft** tanácsadói díj **NEM része** a bekerülési értéknek, azonnal P&L ráfordítás!")
        if goodwill_raw >= 0:
            st.success(f"3. **Goodwill kalkuláció:** {vetelar_atadott:,.1f} + {nci_ertek:,.1f} − {ina_fv:,.1f} = **{gw_ertek:,.1f} M Ft Goodwill** (évente IAS 36 értékvesztés-teszt kötelező!).")
        else:
            st.warning(f"3. **Nyereséges vétel (Bargain Purchase):** {vetelar_atadott:,.1f} + {nci_ertek:,.1f} − {ina_fv:,.1f} = **−{badwill_nyereseg:,.1f} M Ft**. Újraellenőrzés után azonnal **P&L nyereség**!")

        if ic_keszlet_nyereseg > 0:
            st.markdown("#### 🔄 Csoporton belüli (Intercompany) nem realizált eredmény kiszűrése:")
            if "Downstream" in ic_irany:
                anya_terheles = ic_keszlet_nyereseg
                nci_terheles = 0.0
                magyarazat = "Downstream ügyletnél (Anya → Leány) a teljes nem realizált nyereség az Anyavállalat eredményét csökkenti."
            else:
                anya_terheles = ic_keszlet_nyereseg * anya_arany
                nci_terheles = ic_keszlet_nyereseg * nci_arany
                magyarazat = f"Upstream ügyletnél (Leány → Anya) a kiszűrést meg kell osztani az Anya ({tulajdoni_hanyad}%) és az NCI ({100-tulajdoni_hanyad}%) között."

            st.info(
                f"**Könyvelési hatás a konszolidált beszámolóban:**\n"
                f"- Készletek értékének csökkentése: **−{ic_keszlet_nyereseg:,.1f} M Ft**\n"
                f"- Anyavállalatra jutó eredmény csökkentése: **−{anya_terheles:,.1f} M Ft**\n"
                f"- NCI-re jutó eredmény csökkentése: **−{nci_terheles:,.1f} M Ft**\n\n"
                f"*{magyarazat}*"
            )
# ------------------------------------------
# TAB 3: KULCS IFRS KALKULÁTOROK (IFRS 16, IAS 36, IFRS 15)
# ------------------------------------------
with tab3:
    st.subheader("🧮 Kulcsfontosságú IFRS Számológépek")
    calc_tipus = st.radio(
        "Válassz számítást:",
        [
            "IFRS 16 – Lízingkötelezettség és Használati jog eszköz (ROU Asset)",
            "IAS 36 – Eszközök értékvesztése (Megtérülő érték teszt)",
            "IFRS 15 – Tranzakciós ár allokációja (Önálló értékesítési árak alapján)"
        ],
        horizontal=True
    )

    st.markdown("---")

    # 1. IFRS 16 LÍZING KALKULÁTOR
    if "IFRS 16" in calc_tipus:
        st.markdown("### 📑 IFRS 16 – Lízingbevevői elszámolás és ütemterv")
        c1, c2 = st.columns([1, 1.4])
        with c1:
            eves_lizingdij = st.number_input("Éves lízingdíj (M Ft):", 1.0, 5000.0, 20.0, step=1.0)
            futamido_ev = st.slider("Lízing futamideje (év):", 1, 15, 5)
            diszkont_kamat = st.slider("Inkrementális hitelkamatláb (%):", 1.0, 20.0, 6.0, step=0.5)
            fizetes_utem = st.radio("Díjfizetés ütemezése:", ["Utólagos (év végén)", "Előre fizetett (év elején)"])
            kezdeti_ktg = st.number_input("Kezdeti közvetlen költségek (M Ft):", 0.0, 500.0, 2.0, step=0.5)
            elore_fizetett_dij = st.number_input("Szerződéskötéskor előre fizetett díj (M Ft):", 0.0, 1000.0, 0.0, step=1.0)

        with c2:
            r = diszkont_kamat / 100.0
            pv_kotelezettseg = 0.0
            for t in range(1, futamido_ev + 1):
                idoszak = t if "Utólagos" in fizetes_utem else (t - 1)
                pv_kotelezettseg += eves_lizingdij / ((1 + r) ** idoszak)

            rou_asset = pv_kotelezettseg + kezdeti_ktg + elore_fizetett_dij
            eves_ecsk = rou_asset / futamido_ev

            m1, m2, m3 = st.columns(3)
            m1.metric("Kezdő Lízingkötelezettség (PV)", f"{pv_kotelezettseg:,.2f} M Ft")
            m2.metric("Használati jog eszköz (ROU)", f"{rou_asset:,.2f} M Ft")
            m3.metric("Éves lineáris ÉCS (P&L)", f"{eves_ecsk:,.2f} M Ft / év")

            sorok = []
            nyito = pv_kotelezettseg
            for ev in range(1, futamido_ev + 1):
                if "Utólagos" in fizetes_utem:
                    kamat = nyito * r
                    torlesztes = eves_lizingdij - kamat
                    zaro = nyito - torlesztes
                else:
                    torlesztes_elso = eves_lizingdij
                    kamat = (nyito - torlesztes_elso) * r
                    zaro = nyito - torlesztes_elso + kamat
                    torlesztes = eves_lizingdij - kamat

                sorok.append({
                    "Év": ev,
                    "Nyitó kötelezettség": round(nyito, 2),
                    "Lízingdíj": round(eves_lizingdij, 2),
                    "Kamatráfordítás (P&L)": round(kamat, 2),
                    "Tőketörlesztés": round(torlesztes, 2),
                    "Záró kötelezettség": round(max(zaro, 0.0), 2),
                    "ROU ÉCS (P&L)": round(eves_ecsk, 2)
                })
                nyito = max(zaro, 0.0)

            st.dataframe(pd.DataFrame(sorok), use_container_width=True, hide_index=True)

    # 2. IAS 36 ÉRTÉKVESZTÉS KALKULÁTOR
    elif "IAS 36" in calc_tipus:
        st.markdown("### 📉 IAS 36 – Megtérülő érték és Értékvesztés teszt")
        c1, c2 = st.columns([1, 1.2])
        with c1:
            konyv_szerinti = st.number_input("Eszköz / CGU könyv szerinti értéke (M Ft):", 1.0, 50000.0, 500.0, step=10.0)
            valos_ertek = st.number_input("Valós érték / Fair Value (M Ft):", 0.0, 50000.0, 440.0, step=10.0)
            ertekesitesi_ktg = st.number_input("Értékesítési költségek (M Ft):", 0.0, 5000.0, 15.0, step=5.0)
            hasznalati_ertek = st.number_input("Használati érték / Value in Use – diszkontált CF (M Ft):", 0.0, 50000.0, 455.0, step=10.0)

        with c2:
            fv_minus_cos = max(valos_ertek - ertekesitesi_ktg, 0.0)
            megterulo_ertek = max(fv_minus_cos, hasznalati_ertek)
            ertekvesztes = max(konyv_szerinti - megterulo_ertek, 0.0)

            m1, m2, m3 = st.columns(3)
            m1.metric("FV mínusz értékesítési ktg", f"{fv_minus_cos:,.1f} M Ft")
            m2.metric("Megtérülő érték (Magasabbik)", f"{megterulo_ertek:,.1f} M Ft")
            m3.metric("Elszámolandó értékvesztés", f"{ertekvesztes:,.1f} M Ft")

            if ertekvesztes > 0:
                st.error(
                    f"**Értékvesztés szükséges!** A könyv szerinti érték ({konyv_szerinti:,.1f} M Ft) meghaladja a megtérülő értéket ({megterulo_ertek:,.1f} M Ft). "
                    f"Azonnal **{ertekvesztes:,.1f} M Ft** értékvesztést kell elszámolni a P&L-ben."
                )
            else:
                st.success(f"**Nincs értékvesztés!** A megtérülő érték ({megterulo_ertek:,.1f} M Ft) fedezi a könyv szerinti értéket ({konyv_szerinti:,.1f} M Ft).")

    # 3. IFRS 15 TRANZAKCIÓS ÁR ALLOKÁCIÓ
    else:
        st.markdown("### 📦 IFRS 15 – Csomagajánlat tranzakciós árának felosztása (SSP)")
        csomag_ar = st.number_input("Teljes szerződéses csomagár (ezer Ft):", 10.0, 100000.0, 300.0, step=10.0)

        c1, c2, c3 = st.columns(3)
        ssp_1 = c1.number_input("1. Teljesítési kötelem SSP (pl. Készülék):", 0.0, 50000.0, 180.0, step=10.0)
        ssp_2 = c2.number_input("2. Teljesítési kötelem SSP (pl. Előfizetés):", 0.0, 50000.0, 150.0, step=10.0)
        ssp_3 = c3.number_input("3. Teljesítési kötelem SSP (pl. Garancia/Support):", 0.0, 50000.0, 30.0, step=5.0)

        osszes_ssp = ssp_1 + ssp_2 + ssp_3
        if osszes_ssp > 0:
            allokalt_1 = csomag_ar * (ssp_1 / osszes_ssp)
            allokalt_2 = csomag_ar * (ssp_2 / osszes_ssp)
            allokalt_3 = csomag_ar * (ssp_3 / osszes_ssp)
            kedvezmeny = osszes_ssp - csomag_ar

            st.info(f"Összes önálló értékesítési ár (SSP): **{osszes_ssp:,.1f} eFt** | Csomagkedvezmény: **{kedvezmeny:,.1f} eFt**")
            res_df = pd.DataFrame([
                {"Teljesítési kötelem": "1. Kötelem (pl. Eszköz átadáskor)", "Önálló ár (SSP)": ssp_1, "Arány (%)": round(100*ssp_1/osszes_ssp, 1), "Allokált bevétel (eFt)": round(allokalt_1, 2)},
                {"Teljesítési kötelem": "2. Kötelem (pl. Szolgáltatás időben)", "Önálló ár (SSP)": ssp_2, "Arány (%)": round(100*ssp_2/osszes_ssp, 1), "Allokált bevétel (eFt)": round(allokalt_2, 2)},
                {"Teljesítési kötelem": "3. Kötelem (pl. Kiegészítő support)", "Önálló ár (SSP)": ssp_3, "Arány (%)": round(100*ssp_3/osszes_ssp, 1), "Allokált bevétel (eFt)": round(allokalt_3, 2)},
            ])
            st.dataframe(res_df, use_container_width=True, hide_index=True)
# ------------------------------------------
# TAB 4: KOMPLETT BGE / CORVINUS VIZSGASZIMULÁTOR
# ------------------------------------------
with tab4:
    st.subheader("🎓 BGE & Corvinus Típusú Komplett IFRS Vizsgaszimulátor")
    st.markdown(
        "Válassz egy komplett vizsgasort! Számold ki papíron vagy Excelben az egymásra épülő részfeladatokat, "
        "írd be a válaszaidat, majd a végén kérd a **teljes vizsga kiértékelését és a részletes megoldókulcsot**."
    )

    try:
                df_exams = pd.read_csv("ifrs_exams.csv", sep=";", on_bad_lines="skip")

    except FileNotFoundError:
        st.error("Hiányzik az `ifrs_exams.csv` fájl a repóból! Hozd létre az adatbázist.")
        st.stop()

    vizsga_lista = df_exams["Vizsga_Cim"].unique().tolist()
    valasztott_vizsga = st.selectbox("📋 Válassz komplett vizsgasort:", vizsga_lista)

    aktualis_feladatok = df_exams[df_exams["Vizsga_Cim"] == valasztott_vizsga].reset_index(drop=True)

    st.info(f"A vizsgasor **{len(aktualis_feladatok)} részfeladatból** áll. Minden helyes válasz 1 pontot ér (tűréshatár: ±0,25).")
    st.markdown("---")

    felhasznalo_valaszok = {}

    for idx, row in aktualis_feladatok.iterrows():
        st.markdown(f"### Feladat {row['Feladat_Kod']} – *{row['Témakör']}*")
        st.write(row["Esettanulmany_Leiras"])
        st.markdown(f"**❓ Kérdés:** {row['Kerdes']}")

        felhasznalo_valaszok[row["Feladat_Kod"]] = st.number_input(
            f"Válaszod ({row['Mertekegyseg']}):",
            value=0.0,
            step=0.5,
            key=f"exam_{row['Vizsga_ID']}_{row['Feladat_Kod']}"
        )
        st.markdown("---")

    if st.button("📝 Komplett vizsga beadása és kiértékelése", type="primary"):
        osszes_pont = len(aktualis_feladatok)
        elert_pont = 0

        for idx, row in aktualis_feladatok.iterrows():
            user_ans = felhasznalo_valaszok[row["Feladat_Kod"]]
            helyes_ans = float(row["Helyes_Valasz"])
            if abs(user_ans - helyes_ans) <= 0.25:
                elert_pont += 1

        szazalek = (elert_pont / osszes_pont) * 100

        if szazalek >= 88:
            jegy = "5 (Jeles)"
        elif szazalek >= 75:
            jegy = "4 (Jó)"
        elif szazalek >= 62:
            jegy = "3 (Közepes)"
        elif szazalek >= 50:
            jegy = "2 (Elégséges)"
        else:
            jegy = "1 (Elégtelen)"

        st.markdown("## 📊 Vizsgaeredmény és Kiértékelés")
        m1, m2, m3 = st.columns(3)
        m1.metric("Elért pontszám", f"{elert_pont} / {osszes_pont} pont")
        m2.metric("Százalékos teljesítmény", f"{szazalek:.0f}%")
        m3.metric("Javasolt érdemjegy", jegy)

        if szazalek >= 50:
            st.success("Gratulálok, sikeres vizsga! Nézd át az alábbi részletes megoldókulcsot is.")
        else:
            st.error("A vizsga most nem érte el az 50%-os minimumot. Nézd át a levezetéseket és próbáld újra!")

        st.markdown("### 📖 Részletes Megoldókulcs és Levezetés")
        for idx, row in aktualis_feladatok.iterrows():
            user_ans = felhasznalo_valaszok[row["Feladat_Kod"]]
            helyes_ans = float(row["Helyes_Valasz"])
            jo_e = abs(user_ans - helyes_ans) <= 0.25
            ikon = "✅" if jo_e else "❌"

            with st.expander(f"{ikon} {row['Feladat_Kod']} ({row['Témakör']}) – Helyes válasz: {helyes_ans} {row['Mertekegyseg']} | Te válaszod: {user_ans}", expanded=not jo_e):
                st.markdown(f"**Lépésről lépésre levezetés:**\n\n{row['Levezetes']}")

