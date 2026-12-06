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
# TAB 3: TELJES IFRS KALKULÁTOR SUITE (8 SZÁMOLÓGÉP)
# ------------------------------------------
with tab3:
    st.subheader("🧮 Teljes IFRS Kalkulátor Suite (Minden kulcsszabály)")
    calc_tipus = st.selectbox(
        "Válassz IFRS / IAS kalkulátort:",
        [
            "1. IFRS 16 – Lízingek (PV, ROU Asset és teljes ütemterv)",
            "2. IAS 36 – Eszközök értékvesztése (P&L és OCI bontással)",
            "3. IFRS 15 – Tranzakciós ár allokációja (SSP csomagajánlat)",
            "4. IAS 16 & IAS 37 – Beruházás, Komponens ÉCS & Leszerelési céltartalék",
            "5. IAS 23 – Hitelfelvételi költségek aktiválása (Cél- és általános hitel)",
            "6. IAS 12 – Halasztott adó (DTA / DTL) kalkulátor",
            "7. IFRS 9 & IAS 32 – Effektív kamat (EIR), ECL & Átváltoztatható kötvény",
            "8. IAS 33 & IAS 7 – Basic/Diluted EPS & Indirekt Operating Cash Flow",
            "9. IAS 2 & IAS 38 – Készletek (NRV) & Kutatás-fejlesztés aktiválás",
            "10. IAS 21 – Devizás tételek fordulónapi átértékelése (Monetáris vs. Nem monetáris)",
            "11. IAS 19 & IFRS 2 – Nyugdíjterv (DBP) & Részvényalapú kifizetések"
        ]
    )


    st.markdown("---")

    # 1. IFRS 16 LÍZING KALKULÁTOR
    if calc_tipus.startswith("1."):
        st.markdown("### 📑 IFRS 16 – Lízingbevevői elszámolás és ütemterv")
        c1, c2 = st.columns([1, 1.4])
        with c1:
            eves_lizingdij = st.number_input("Éves lízingdíj (M Ft):", 1.0, 5000.0, 50.0, step=1.0)
            futamido_ev = st.slider("Lízing futamideje (év):", 1, 15, 5)
            diszkont_kamat = st.slider("Inkrementális hitelkamatláb (%):", 1.0, 20.0, 6.0, step=0.5)
            fizetes_utem = st.radio("Díjfizetés ütemezése:", ["Utólagos (év végén)", "Előre fizetett (év elején)"])
            kezdeti_ktg = st.number_input("Kezdeti közvetlen költségek (M Ft):", 0.0, 500.0, 5.0, step=0.5)
            elore_fizetett_dij = st.number_input("Szerződéskötéskor külön előre fizetett díj (M Ft):", 0.0, 1000.0, 0.0, step=1.0)
            lizing_osztonzo = st.number_input("Kapott lízingösztönző / visszatérítés (M Ft):", 0.0, 500.0, 10.0, step=1.0)

        with c2:
            r = diszkont_kamat / 100.0
            pv_kotelezettseg = 0.0
            for t in range(1, futamido_ev + 1):
                idoszak = t if "Utólagos" in fizetes_utem else (t - 1)
                pv_kotelezettseg += eves_lizingdij / ((1 + r) ** idoszak)

            rou_asset = pv_kotelezettseg + kezdeti_ktg + elore_fizetett_dij - lizing_osztonzo
            eves_ecsk = rou_asset / futamido_ev

            m1, m2, m3 = st.columns(3)
            m1.metric("Teljes Lízing PV (1. napon)", f"{pv_kotelezettseg:,.2f} M Ft")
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
                    kamat = (nyito - eves_lizingdij) * r
                    zaro = nyito - eves_lizingdij + kamat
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
    elif calc_tipus.startswith("2."):
        st.markdown("### 📉 IAS 36 – Megtérülő érték és Értékvesztés teszt")
        c1, c2 = st.columns([1, 1.2])
        with c1:
            konyv_szerinti = st.number_input("Eszköz / CGU könyv szerinti értéke (M Ft):", 1.0, 50000.0, 760.0, step=10.0)
            oci_tartalek = st.number_input("Korábbi OCI átértékelési tartalék egyenlege (M Ft):", 0.0, 20000.0, 120.0, step=10.0)
            valos_ertek = st.number_input("Valós érték / Fair Value (M Ft):", 0.0, 50000.0, 620.0, step=10.0)
            ertekesitesi_ktg = st.number_input("Értékesítési költségek (M Ft):", 0.0, 5000.0, 20.0, step=5.0)
            hasznalati_ertek = st.number_input("Használati érték / Value in Use – DCF (M Ft):", 0.0, 50000.0, 590.0, step=10.0)

        with c2:
            fv_minus_cos = max(valos_ertek - ertekesitesi_ktg, 0.0)
            megterulo_ertek = max(fv_minus_cos, hasznalati_ertek)
            teljes_ertekvesztes = max(konyv_szerinti - megterulo_ertek, 0.0)
            oci_terhere = min(teljes_ertekvesztes, oci_tartalek)
            pl_terhere = max(teljes_ertekvesztes - oci_terhere, 0.0)

            m1, m2, m3 = st.columns(3)
            m1.metric("Megtérülő érték", f"{megterulo_ertek:,.1f} M Ft")
            m2.metric("OCI tartalék csökkentése", f"{oci_terhere:,.1f} M Ft")
            m3.metric("P&L értékvesztés ráfordítás", f"{pl_terhere:,.1f} M Ft")

            if teljes_ertekvesztes > 0:
                st.error(
                    f"**Összes értékvesztés: {teljes_ertekvesztes:,.1f} M Ft.** "
                    f"Ebből **{oci_terhere:,.1f} M Ft** az OCI átértékelési tartalékot csökkenti, és **{pl_terhere:,.1f} M Ft** kerül a P&L-be!"
                )
            else:
                st.success(f"**Nincs értékvesztés!** A megtérülő érték ({megterulo_ertek:,.1f} M Ft) fedezi a könyv szerinti értéket.")

    # 3. IFRS 15 TRANZAKCIÓS ÁR ALLOKÁCIÓ
    elif calc_tipus.startswith("3."):
        st.markdown("### 📦 IFRS 15 – Csomagajánlat tranzakciós árának felosztása (SSP)")
        csomag_ar = st.number_input("Teljes szerződéses csomagár (ezer Ft):", 10.0, 100000.0, 480.0, step=10.0)

        c1, c2, c3, c4 = st.columns(4)
        ssp_1 = c1.number_input("1. Kötelem SSP (pl. Eszköz):", 0.0, 50000.0, 400.0, step=10.0)
        ssp_2 = c2.number_input("2. Kötelem SSP (pl. Előfizetés):", 0.0, 50000.0, 200.0, step=10.0)
        ssp_3 = c3.number_input("3. Kötelem SSP (pl. Support):", 0.0, 50000.0, 0.0, step=10.0)
        ssp_4 = c4.number_input("4. Kötelem SSP (pl. Képzés):", 0.0, 50000.0, 0.0, step=10.0)

        osszes_ssp = ssp_1 + ssp_2 + ssp_3 + ssp_4
        if osszes_ssp > 0:
            st.info(f"Összes önálló értékesítési ár (SSP): **{osszes_ssp:,.1f} eFt** | Csomagkedvezmény: **{(osszes_ssp - csomag_ar):,.1f} eFt**")
            res_df = pd.DataFrame([
                {"Kötelem": f"{i+1}. Teljesítési kötelem", "SSP (eFt)": ssp, "Arány (%)": round(100*ssp/osszes_ssp, 1), "Allokált bevétel (eFt)": round(csomag_ar * (ssp/osszes_ssp), 2)}
                for i, ssp in enumerate([ssp_1, ssp_2, ssp_3, ssp_4]) if ssp > 0
            ])
            st.dataframe(res_df, use_container_width=True, hide_index=True)

    # 4. IAS 16 & IAS 37 BERUHÁZÁS ÉS CÉLTARTALÉK
    elif calc_tipus.startswith("4."):
        st.markdown("### 🏗️ IAS 16 & IAS 37 – Bekerülési érték, Leszerelési céltartalék & Unwinding")
        c1, c2 = st.columns([1, 1.2])
        with c1:
            vetelar_eszkoz = st.number_input("Vételár / Kivitelezési számlák (M Ft):", 0.0, 50000.0, 4000.0, step=50.0)
            uzembe_helyezes = st.number_input("Szállítás, szerelés, próbaüzem (M Ft):", 0.0, 5000.0, 200.0, step=10.0)
            nem_aktivalhato = st.number_input("Betanítás, adminisztráció, átadó ünnepség (M Ft):", 0.0, 2000.0, 100.0, step=10.0)
            leszereles_fv = st.number_input("Jövőbeli leszerelési/helyreállítási költség (M Ft):", 0.0, 10000.0, 1000.0, step=50.0)
            hasznos_ev = st.slider("Hasznos élettartam (év):", 1, 40, 10)
            maradvany_ertek = st.number_input("Maradványérték (M Ft):", 0.0, 10000.0, 263.2, step=10.0)
            diszkont_r = st.slider("Céltartalék diszkontráta (%):", 1.0, 15.0, 8.0, step=0.5)

        with c2:
            r = diszkont_r / 100.0
            celtartalek_pv = leszereles_fv / ((1 + r) ** hasznos_ev)
            bekerulesi_ertek = vetelar_eszkoz + uzembe_helyezes + celtartalek_pv
            eves_ecs = max(bekerulesi_ertek - maradvany_ertek, 0.0) / hasznos_ev
            elso_evi_unwinding = celtartalek_pv * r

            m1, m2, m3 = st.columns(3)
            m1.metric("Aktivált bekerülési érték", f"{bekerulesi_ertek:,.2f} M Ft")
            m2.metric("Leszerelési céltartalék (PV)", f"{celtartalek_pv:,.2f} M Ft")
            m3.metric("1. évi ÉCS + Kamat (P&L)", f"{(eves_ecs + elso_evi_unwinding):,.2f} M Ft")

            st.write(f"- **Azonnal P&L ráfordítás (nem aktiválható):** {nem_aktivalhato:,.2f} M Ft")
            st.write(f"- **Éves értékcsökkenés:** {eves_ecs:,.2f} M Ft / év")
            st.write(f"- **1. évi céltartalék kamatfelhalmozás (Unwinding):** {elso_evi_unwinding:,.2f} M Ft")
    # 5. IAS 23 HITELFELVÉTELI KÖLTSÉGEK AKTIVÁLÁSA
    elif calc_tipus.startswith("5."):
        st.markdown("### 💰 IAS 23 – Hitelfelvételi költségek aktiválása")
        c1, c2 = st.columns([1, 1.2])
        with c1:
            celhitel_osszeg = st.number_input("Célhitel összege (M Ft):", 0.0, 50000.0, 500.0, step=50.0)
            celhitel_kamat = st.number_input("Célhitel kamatlába (%):", 0.0, 25.0, 7.0, step=0.5)
            atmeneti_befektetes_hozam = st.number_input("Célhitel átmeneti befektetésének kamathozama (M Ft):", 0.0, 2000.0, 0.0, step=1.0)
            alt_hitel_osszeg = st.number_input("Általános hitelekből felhasznált átlagos összeg (M Ft):", 0.0, 50000.0, 300.0, step=50.0)
            alt_hitel_atlag_kamat = st.number_input("Általános hitelek súlyozott átlagkamata (%):", 0.0, 25.0, 10.0, step=0.5)
            aktiv_honapok = st.slider("Aktív építési hónapok száma (leállások nélkül):", 1, 12, 12)

        with c2:
            ido_arany = aktiv_honapok / 12.0
            celhitel_akt = max((celhitel_osszeg * (celhitel_kamat / 100.0) * ido_arany) - atmeneti_befektetes_hozam, 0.0)
            alt_hitel_akt = alt_hitel_osszeg * (alt_hitel_atlag_kamat / 100.0) * ido_arany
            osszes_akt = celhitel_akt + alt_hitel_akt

            m1, m2, m3 = st.columns(3)
            m1.metric("Célhitel aktiválható kamata", f"{celhitel_akt:,.2f} M Ft")
            m2.metric("Általános hitel aktiválható kamata", f"{alt_hitel_akt:,.2f} M Ft")
            m3.metric("Összesen aktivált kamat", f"{osszes_akt:,.2f} M Ft")

            st.info(
                f"**IAS 23 szabály:** A beruházás bekerülési értékét **{osszes_akt:,.2f} M Ft** növeli. "
                "A rendkívüli leállások hónapjaira eső, illetve a használatbavétel utáni kamatok közvetlenül a P&L-t terhelik."
            )

    # 6. IAS 12 HALASZTOTT ADÓ (DTA / DTL)
    elif calc_tipus.startswith("6."):
        st.markdown("### 🏛️ IAS 12 – Halasztott adókövetelés (DTA) és -kötelezettség (DTL)")
        c1, c2 = st.columns([1, 1.2])
        with c1:
            ado_kulcs = st.number_input("Társasági adókulcs (%):", 1.0, 40.0, 9.0, step=0.5)
            tetel_tipus = st.radio("Mérlegtétel típusa:", ["Eszköz (pl. Tárgyi eszköz, Vevő)", "Kötelezettség (pl. Céltartalék, Lízingköt.)"])
            kv_ertek = st.number_input("IFRS könyv szerinti érték (M Ft):", 0.0, 50000.0, 400.0, step=10.0)
            ado_alap = st.number_input("Adótörvény szerinti adóalap (M Ft):", 0.0, 50000.0, 250.0, step=10.0)
            veszteseg_elhatarolas = st.number_input("Megtérülő elhatárolt adóveszteség (M Ft):", 0.0, 50000.0, 0.0, step=10.0)

        with c2:
            r_ado = ado_kulcs / 100.0
            if "Eszköz" in tetel_tipus:
                kulonbseg = kv_ertek - ado_alap
            else:
                kulonbseg = ado_alap - kv_ertek

            veszteseg_dta = veszteseg_elhatarolas * r_ado

            if kulonbseg > 0:
                dtl = kulonbseg * r_ado
                dta = veszteseg_dta
                allapot = f"Adóköteles átmeneti különbözet: **{kulonbseg:,.1f} M Ft → DTL keletkezik!**"
            else:
                dtl = 0.0
                dta = (abs(kulonbseg) * r_ado) + veszteseg_dta
                allapot = f"Levonható átmeneti különbözet: **{abs(kulonbseg):,.1f} M Ft → DTA keletkezik!**"

            m1, m2, m3 = st.columns(3)
            m1.metric("Halasztott adókövetelés (DTA)", f"{dta:,.2f} M Ft")
            m2.metric("Halasztott adókötelezettség (DTL)", f"{dtl:,.2f} M Ft")
            m3.metric("Nettó mérlegpozíció", f"{(dta - dtl):+,.2f} M Ft")
            st.info(allapot)
    # 7. IFRS 9 & IAS 32 PÉNZÜGYI INSTRUMENTUMOK
    elif calc_tipus.startswith("7."):
        st.markdown("### 💳 IFRS 9 & IAS 32 – Effektív kamat (EIR), ECL & Átváltoztatható kötvény")
        sub_pi = st.radio(
            "Válassz pénzügyi instrumentum számítást:",
            ["Amortizált bekerülési érték & Effektív kamat táblázat (IFRS 9)", "Átváltoztatható kötvény szétbontása (IAS 32)", "Várható hitelezési veszteség – ECL (IFRS 9)"],
            horizontal=True
        )

        if "Amortizált" in sub_pi:
            c1, c2 = st.columns([1, 1.4])
            with c1:
                nevertek = st.number_input("Kötvény névértéke (M Ft):", 10.0, 50000.0, 1000.0, step=50.0)
                vetelar_kotv = st.number_input("Vételár / Kibocsátási ár (M Ft):", 10.0, 50000.0, 950.0, step=10.0)
                tranz_ktg = st.number_input("Tranzakciós költség (M Ft):", 0.0, 1000.0, 10.0, step=5.0)
                nevleges_kamat = st.number_input("Névleges kuponkamat (%):", 0.0, 20.0, 5.0, step=0.5)
                eir_kamat = st.number_input("Effektív kamatláb – EIR (%):", 0.1, 25.0, 6.90, step=0.1)
                futamido_kotv = st.slider("Futamidő (év):", 1, 10, 3)

            with c2:
                kezdo_ac = vetelar_kotv + tranz_ktg
                kupon_ft = nevertek * (nevleges_kamat / 100.0)
                tab_ac = []
                nyito_ac = kezdo_ac
                for ev in range(1, futamido_kotv + 1):
                    eff_kamat_ft = nyito_ac * (eir_kamat / 100.0)
                    zaro_ac = nyito_ac + eff_kamat_ft - kupon_ft
                    tab_ac.append({
                        "Év": ev,
                        "Nyitó amort. érték": round(nyito_ac, 2),
                        "Effektív kamat (P&L)": round(eff_kamat_ft, 2),
                        "Kupon pénzáram": round(kupon_ft, 2),
                        "Záró amort. érték": round(zaro_ac, 2)
                    })
                    nyito_ac = zaro_ac
                st.metric("Kezdő amortizált bekerülési érték", f"{kezdo_ac:,.2f} M Ft")
                st.dataframe(pd.DataFrame(tab_ac), use_container_width=True, hide_index=True)

        elif "Átváltoztatható" in sub_pi:
            c1, c2 = st.columns([1, 1.2])
            with c1:
                kibocsatasi_ertek = st.number_input("Kibocsátott átváltoztatható kötvény névértéke (M Ft):", 10.0, 50000.0, 1000.0, step=50.0)
                kupon_pct = st.number_input("Kötvény kuponkamata (%):", 0.0, 15.0, 4.0, step=0.5)
                piaci_kamat_pct = st.number_input("Hasonló sima kötvény piaci kamatlába (%):", 1.0, 20.0, 8.0, step=0.5)
                ev_szam = st.slider("Futamidő (év):", 1, 10, 3, key="ias32_ev")

            with c2:
                r_p = piaci_kamat_pct / 100.0
                kupon_osszeg = kibocsatasi_ertek * (kupon_pct / 100.0)
                pv_kuponok = sum(kupon_osszeg / ((1 + r_p) ** t) for t in range(1, ev_szam + 1))
                pv_toke = kibocsatasi_ertek / ((1 + r_p) ** ev_szam)
                kot_komponens = pv_kuponok + pv_toke
                sajat_toke_komponens = kibocsatasi_ertek - kot_komponens

                m1, m2 = st.columns(2)
                m1.metric("Pénzügyi kötelezettség (PV)", f"{kot_komponens:,.2f} M Ft")
                m2.metric("Saját tőke komponens (Opció)", f"{sajat_toke_komponens:,.2f} M Ft")

        else:
            c1, c2 = st.columns([1, 1.2])
            with c1:
                ead = st.number_input("Kitettség összege – EAD (M Ft):", 1.0, 100000.0, 1000.0, step=50.0)
                stage = st.radio("IFRS 9 besorolás:", ["Stage 1 (12 hónapos PD)", "Stage 2 (Lifetime PD)", "Stage 3 (Értékvesztett – 100% PD)"])
                pd_pct = st.number_input("Nemteljesítési valószínűség – PD (%):", 0.0, 100.0, 15.0 if "Stage 2" in stage else 2.0, step=0.5)
                lgd_pct = st.number_input("Veszteségráta nemteljesítéskor – LGD (%):", 0.0, 100.0, 40.0, step=5.0)
            with c2:
                eff_pd = 100.0 if "Stage 3" in stage else pd_pct
                ecl = ead * (eff_pd / 100.0) * (lgd_pct / 100.0)
                st.metric("Elszámolandó várható hitelezési veszteség (ECL)", f"{ecl:,.2f} M Ft")

    # 8. IAS 33 EPS & IAS 7 CASH FLOW
    elif calc_tipus.startswith("8."):
        st.markdown("### 📈 IAS 33 (EPS) & IAS 7 (Működési Cash Flow)")
        sub_eps = st.radio("Válassz kalkulátort:", ["IAS 33 – Basic & Diluted EPS", "IAS 7 – Indirekt Működési Cash Flow (OCF)"], horizontal=True)


        if "IAS 33" in sub_eps:
            c1, c2 = st.columns([1, 1.2])
            with c1:
                adozott_eredmeny = st.number_input("Adózott eredmény (M Ft):", -10000.0, 50000.0, 900.0, step=20.0)
                elsobbsegi_osztalek = st.number_input("Elsőbbségi osztalék (M Ft):", 0.0, 5000.0, 60.0, step=10.0)
                nyito_reszveny_mdb = st.number_input("Nyitó törzsrészvény darabszám (millió db):", 0.1, 1000.0, 10.0, step=1.0)
                uj_reszveny_mdb = st.number_input("Év közben piaci áron kibocsátott új részvény (millió db):", 0.0, 1000.0, 4.0, step=0.5)
                honapok_hatra = st.slider("Új részvények hátralévő hónapjainak száma az évben:", 0, 12, 6)
                opcio_mdb = st.number_input("Munkavállalói részvényopciók (millió db):", 0.0, 500.0, 2.0, step=0.5)
                lehivasi_ar = st.number_input("Opció lehívási ára (Ft/db):", 1.0, 100000.0, 1500.0, step=100.0)
                piaci_ar = st.number_input("Részvény átlagos piaci árfolyama (Ft/db):", 1.0, 100000.0, 2000.0, step=100.0)

            with c2:
                torzs_eredmeny = adozott_eredmeny - elsobbsegi_osztalek
                sulyozott_db = nyito_reszveny_mdb + (uj_reszveny_mdb * (honapok_hatra / 12.0))
                basic_eps = torzs_eredmeny / sulyozott_db if sulyozott_db > 0 else 0.0

                if opcio_mdb > 0 and piaci_ar > lehivasi_ar:
                    ingyenes_db = opcio_mdb - ((opcio_mdb * lehivasi_ar) / piaci_ar)
                else:
                    ingyenes_db = 0.0

                diluted_eps = torzs_eredmeny / (sulyozott_db + ingyenes_db) if (sulyozott_db + ingyenes_db) > 0 else 0.0

                m1, m2, m3 = st.columns(3)
                m1.metric("Basic EPS", f"{basic_eps:,.2f} Ft/db")
                m2.metric("Hígító ingyenes részvények", f"{ingyenes_db:,.2f} M db")
                m3.metric("Diluted EPS", f"{diluted_eps:,.2f} Ft/db")

        else:
            c1, c2 = st.columns([1, 1.2])
            with c1:
                ebt = st.number_input("Adózás előtti eredmény (M Ft):", -10000.0, 50000.0, 500.0, step=20.0)
                ecs_cf = st.number_input("Értékcsökkenés és értékvesztés (+ M Ft):", 0.0, 20000.0, 120.0, step=10.0)
                befektetesi_eredmeny = st.number_input("Eszközértékesítés eredménye (+ nyereség / - veszteség, M Ft):", -5000.0, 5000.0, 30.0, step=5.0)
                keszlet_valt = st.number_input("Készletek állományváltozása (+ nőtt / - csökkent, M Ft):", -10000.0, 10000.0, 0.0, step=10.0)
                vevo_valt = st.number_input("Vevőkövetelések változása (+ nőtt / - csökkent, M Ft):", -10000.0, 10000.0, 80.0, step=10.0)
                szallito_valt = st.number_input("Szállítói kötelezettségek változása (+ nőtt / - csökkent, M Ft):", -10000.0, 10000.0, -50.0, step=10.0)
                fizetett_ado = st.number_input("Ténylegesen kifizetett nyereségadó (M Ft):", 0.0, 10000.0, 40.0, step=5.0)

            with c2:
                ocf = ebt + ecs_cf - befektetesi_eredmeny - keszlet_valt - vevo_valt + szallito_valt - fizetett_ado
                st.metric("Működési tevékenységből származó nettó Cash Flow (OCF)", f"{ocf:,.1f} M Ft")
    # 9. IAS 21 DEVIZÁS TÉTELEK ÉS KÜLFÖLDI LEÁNYVÁLLALAT ÁTSZÁMÍTÁSA
    elif calc_tipus.startswith("9."):
        st.markdown("### 💱 IAS 21 – Devizás tételek & Külföldi leányvállalat átszámítása")
        sub_21 = st.radio("Válassz számítást:", ["Egyedi devizás tétel átértékelése", "Külföldi leányvállalat átszámítása (FCTR – OCI)"], horizontal=True)

        if "Egyedi" in sub_21:
            c1, c2 = st.columns([1, 1.2])
            with c1:
                deviza_tipus = st.radio("Tétel jellege:", ["Monetáris tétel (Vevő, Szállító, Devizahitel, Bank)", "Nem monetáris tétel bekerülési értéken (Tárgyi eszköz, Készlet, Előleg)"])
                irany = st.radio("Pozíció:", ["Eszköz / Követelés", "Kötelezettség / Tartozás"])
                deviza_osszeg = st.number_input("Deviza összeg (ezer EUR/USD):", 1.0, 100000.0, 100.0, step=10.0)
                bekerulesi_arf = st.number_input("Bekerüléskori árfolyam (Ft/deviza):", 100.0, 1000.0, 390.0, step=1.0)
                fordulonapi_arf = st.number_input("Fordulónapi árfolyam (Ft/deviza):", 100.0, 1000.0, 400.0, step=1.0)

            with c2:
                if "Nem monetáris" in deviza_tipus:
                    st.warning("**IAS 21.23 szabály:** A bekerülési értéken nyilvántartott nem monetáris tételeket **TILOS** átértékelni a fordulónapon! Árfolyam-különbözet: **0,00 M Ft**.")
                else:
                    elteres = (fordulonapi_arf - bekerulesi_arf) * deviza_osszeg / 1000.0
                    arf_kulonbozet_mft = elteres if "Eszköz" in irany else -elteres
                    if arf_kulonbozet_mft >= 0:
                        st.success(f"**Árfolyamnyereség (P&L):** +{arf_kulonbozet_mft:,.2f} M Ft")
                    else:
                        st.error(f"**Árfolyamveszteség (P&L):** {arf_kulonbozet_mft:,.2f} M Ft")
        else:
            c1, c2 = st.columns([1, 1.2])
            with c1:
                nyito_netto_eszkoz_dev = st.number_input("Nyitó nettó eszközök (ezer EUR):", 10.0, 100000.0, 1000.0, step=50.0)
                targyevi_eredmeny_dev = st.number_input("Tárgyévi adózott eredmény (ezer EUR):", -50000.0, 50000.0, 200.0, step=20.0)
                nyito_arf = st.number_input("Nyitó árfolyam (Ft/EUR):", 100.0, 1000.0, 380.0, step=1.0)
                atlag_arf = st.number_input("Éves átlagárfolyam (Ft/EUR):", 100.0, 1000.0, 390.0, step=1.0)
                zaro_arf = st.number_input("Záró árfolyam (Ft/EUR):", 100.0, 1000.0, 400.0, step=1.0)

            with c2:
                zaro_netto_eszkoz_huf = ((nyito_netto_eszkoz_dev + targyevi_eredmeny_dev) * zaro_arf) / 1000.0
                historikus_plusz_atlag_huf = ((nyito_netto_eszkoz_dev * nyito_arf) + (targyevi_eredmeny_dev * atlag_arf)) / 1000.0
                fctr_oci = zaro_netto_eszkoz_huf - historikus_plusz_atlag_huf

                m1, m2 = st.columns(2)
                m1.metric("Záró nettó eszközök (HUF)", f"{zaro_netto_eszkoz_huf:,.2f} M Ft")
                m2.metric("Átszámítási különbözet (OCI – FCTR)", f"{fctr_oci:+,.2f} M Ft")

    # 10. IAS 19 MEGHATÁROZOTT JUTTATÁSI TERV (DBP)
    elif calc_tipus.startswith("10."):
        st.markdown("### 👥 IAS 19 – Meghatározott juttatási terv (DBP) nyugdíjkalkulátor")
        c1, c2 = st.columns([1, 1.2])
        with c1:
            nyito_pvk = st.number_input("Nyitó kötelezettség jelenértéke – PVDBO (M Ft):", 0.0, 50000.0, 1000.0, step=50.0)
            nyito_terveszkoz = st.number_input("Nyitó terveszközök valós értéke (M Ft):", 0.0, 50000.0, 800.0, step=50.0)
            diszkont_ias19 = st.number_input("Diszkontráta (%):", 0.5, 20.0, 5.0, step=0.5)
            szolgalati_ktg = st.number_input("Tárgyévi szolgálati idő költsége – Current Service Cost (M Ft):", 0.0, 5000.0, 120.0, step=10.0)
            befizetes_hozzajarulas = st.number_input("Vállalat befizetése az alapba (M Ft):", 0.0, 5000.0, 90.0, step=10.0)
            zaro_pvk_aktualis = st.number_input("Záró kötelezettség aktuáriusi becslése (M Ft):", 0.0, 50000.0, 1100.0, step=50.0)
            zaro_terveszkoz_valos = st.number_input("Záró terveszközök tényleges valós értéke (M Ft):", 0.0, 50000.0, 860.0, step=50.0)

        with c2:
            r19 = diszkont_ias19 / 100.0
            netto_kamat_pl = (nyito_pvk - nyito_terveszkoz) * r19
            teljes_pl_ias19 = szolgalati_ktg + netto_kamat_pl
            vart_zaro_pvk = nyito_pvk * (1 + r19) + szolgalati_ktg
            vart_zaro_eszkoz = nyito_terveszkoz * (1 + r19) + befizetes_hozzajarulas
            oci_ujraertekeles = (zaro_terveszkoz_valos - vart_zaro_eszkoz) - (zaro_pvk_aktualis - vart_zaro_pvk)
            netto_zaro_kotelezettseg = zaro_pvk_aktualis - zaro_terveszkoz_valos

            m1, m2, m3 = st.columns(3)
            m1.metric("Teljes P&L ráfordítás", f"{teljes_pl_ias19:,.1f} M Ft")
            m2.metric("OCI újraértékelés (+ nyer. / - veszt.)", f"{oci_ujraertekeles:+,.1f} M Ft")
            m3.metric("Záró nettó kötelezettség (Mérleg)", f"{netto_zaro_kotelezettseg:,.1f} M Ft")

    # 11. IFRS 2 RÉSZVÉNYALAPÚ KIFIZETÉSEK
    elif calc_tipus.startswith("11."):
        st.markdown("### 🎟️ IFRS 2 – Részvényalapú kifizetések (Equity vs. Cash-settled)")
        c1, c2 = st.columns([1, 1.2])
        with c1:
            ifrs2_tipus = st.radio("Elszámolás módja:", ["Saját tőkében rendezett (Equity-settled – Grant date FV)", "Készpénzben rendezett (Cash-settled / SAR – Fordulónapi FV)"])
            munkavallalok_szama = st.number_input("Jogosult munkavállalók száma (fő):", 1, 10000, 100, step=10)
            opcio_per_fo = st.number_input("Opciók száma / fő (db):", 1, 10000, 500, step=50)
            opcio_fv = st.number_input("Releváns opció valós érték (Ft/db):", 10.0, 50000.0, 1200.0, step=50.0)
            megszolgalasi_ev = st.slider("Megszolgálási időszak (év):", 1, 5, 3)
            aktualis_ev = st.slider("Melyik évet számoljuk?:", 1, 5, 1)
            varhato_marado_pct = st.slider("Várhatóan maradó munkavállalók aránya (%):", 10, 100, 85, step=5)
            korabban_elszamolt_mft = st.number_input("Előző években elszámolt halmozott ráfordítás (M Ft):", 0.0, 5000.0, 0.0, step=1.0)

        with c2:
            ev_idx = min(aktualis_ev, megszolgálasi_ev)
            teljes_varhato_mft = (munkavallalok_szama * (varhato_marado_pct / 100.0) * opcio_per_fo * opcio_fv) / 1_000_000.0
            halmozott_raf = teljes_varhato_mft * (ev_idx / megszolgálasi_ev)
            targyevi_raf = halmozott_raf - korabban_elszamolt_mft
            ellen_szamla = "Saját tőke tartalék (Equity)" if "Saját tőkében" in ifrs2_tipus else "Pénzügyi kötelezettség (Liability)"

            m1, m2 = st.columns(2)
            m1.metric(f"Halmozott {ellen_szamla}", f"{halmozott_raf:,.2f} M Ft")
            m2.metric("Tárgyévi személyi ráfordítás (P&L)", f"{targyevi_raf:,.2f} M Ft")
    # 12. IAS 2 KÉSZLETEK NRV-ÉRTÉKELÉSE ÉS VISSZAÍRÁSI KORLÁT
    elif calc_tipus.startswith("12."):
        st.markdown("### 📦 IAS 2 – Készletek NRV-értékelése és visszaírási korlát")
        c1, c2 = st.columns([1, 1.2])
        with c1:
            bekerulesi = st.number_input("Eredeti bekerülési érték (M Ft):", 1.0, 50000.0, 100.0, step=5.0)
            korabbi_leiras = st.number_input("Korábbi években elszámolt értékvesztés (M Ft):", 0.0, 20000.0, 15.0, step=5.0)
            eladasi_ar = st.number_input("Becsült eladási ár a fordulónapon (M Ft):", 0.0, 50000.0, 108.0, step=5.0)
            befejezesi_ktg = st.number_input("Befejezési és értékesítési költségek (M Ft):", 0.0, 20000.0, 12.0, step=2.0)

        with c2:
            jelenlegi_kv = bekerulesi - korabbi_leiras
            nrv = max(eladasi_ar - befejezesi_ktg, 0.0)
            # IAS 2.33: a visszaírás nem haladhatja meg az eredeti bekerülési értéket
            uj_merlegertek = min(bekerulesi, nrv)
            pl_hatas = uj_merlegertek - jelenlegi_kv

            m1, m2, m3 = st.columns(3)
            m1.metric("Nettó realizálható érték (NRV)", f"{nrv:,.1f} M Ft")
            m2.metric("Új mérlegérték (IAS 2)", f"{uj_merlegertek:,.1f} M Ft")
            m3.metric("P&L hatás (+ visszaírás / - leírás)", f"{pl_hatas:+,.1f} M Ft")

            if nrv > bekerulesi and korabbi_leiras > 0:
                st.warning("**IAS 2.33 korlát:** Bár az NRV meghaladja az eredeti bekerülési értéket, a visszaírás csak az **eredeti bekerülési értékig** engedélyezett!")

    # 13. IAS 20 ÁLLAMI TÁMOGATÁSOK ELSZÁMOLÁSA
    elif calc_tipus.startswith("13."):
        st.markdown("### 🏛️ IAS 20 – Eszközalapú állami támogatások két módszerének összehasonlítása")
        c1, c2 = st.columns([1, 1.2])
        with c1:
            eszkoz_bekerules = st.number_input("Eszköz bekerülési értéke (M Ft):", 10.0, 50000.0, 1000.0, step=50.0)
            tamogatas_osszeg = st.number_input("Kapott állami támogatás összege (M Ft):", 1.0, 50000.0, 400.0, step=20.0)
            hasznos_elettartam_20 = st.slider("Eszköz hasznos élettartama (év):", 1, 30, 10, key="ias20_ev")
            eltelt_ev_20 = st.slider("Eltelt évek száma a használatbavétel óta:", 1, 30, 1, key="ias20_eltelt")

        with c2:
            ev_20 = min(eltelt_ev_20, hasznos_elettartam_20)
            # 1. módszer: Halasztott bevétel (Deferred Income)
            eves_ecs_1 = eszkoz_bekerules / hasznos_elettartam_20
            eves_tamogatas_bev_1 = tamogatas_osszeg / hasznos_elettartam_20
            netto_pl_hatas = eves_tamogatas_bev_1 - eves_ecs_1
            zaro_eszkoz_1 = eszkoz_bekerules - (eves_ecs_1 * ev_20)
            zaro_halasztott_bev_1 = tamogatas_osszeg - (eves_tamogatas_bev_1 * ev_20)

            # 2. módszer: Bekerülési érték csökkentése
            netto_bekerules_2 = eszkoz_bekerules - tamogatas_osszeg
            eves_ecs_2 = netto_bekerules_2 / hasznos_elettartam_20
            zaro_eszkoz_2 = netto_bekerules_2 - (eves_ecs_2 * ev_20)

            st.metric("Éves nettó P&L hatás (mindkét módszernél azonos!)", f"{netto_pl_hatas:,.1f} M Ft / év")
            comp_df = pd.DataFrame([
                {"Módszer": "1. Halasztott bevételként", "Mérleg Eszköz (M Ft)": round(zaro_eszkoz_1, 1), "Mérleg Halasztott bevétel (M Ft)": round(zaro_halasztott_bev_1, 1), "P&L ÉCS (M Ft)": round(-eves_ecs_1, 1), "P&L Egyéb bevétel (M Ft)": round(eves_tamogatas_bev_1, 1)},
                {"Módszer": "2. Eszközérték csökkentésével", "Mérleg Eszköz (M Ft)": round(zaro_eszkoz_2, 1), "Mérleg Halasztott bevétel (M Ft)": 0.0, "P&L ÉCS (M Ft)": round(-eves_ecs_2, 1), "P&L Egyéb bevétel (M Ft)": 0.0}
            ])
            st.dataframe(comp_df, use_container_width=True, hide_index=True)

    # 14. IFRS 5 ÉRTÉKESÍTÉSRE TARTOTT BEFEKTETETT ESZKÖZÖK
    else:
        st.markdown("### 🏷️ IFRS 5 – Értékesítésre tartott befektetett eszközök (Held for Sale)")
        c1, c2 = st.columns([1, 1.2])
        with c1:
            nyito_kv_5 = st.number_input("Év eleji könyv szerinti érték (M Ft):", 1.0, 50000.0, 200.0, step=10.0)
            hatralevo_ev_5 = st.slider("Hátralévő hasznos élettartam az év elején (év):", 1, 30, 5, key="ifrs5_ev")
            atsorolas_honap = st.slider("Hány hónap telt el az évből az IFRS 5 átsorolásig?:", 0, 12, 6)
            valos_ertek_5 = st.number_input("Valós érték az átsorolás napján (M Ft):", 0.0, 50000.0, 170.0, step=5.0)
            ert_ktg_5 = st.number_input("Értékesítési költségek (M Ft):", 0.0, 5000.0, 8.0, step=1.0)

        with c2:
            idoaranyos_ecs = (nyito_kv_5 / hatralevo_ev_5) * (atsorolas_honap / 12.0)
            kv_atsorolaskor = nyito_kv_5 - idoaranyos_ecs
            fv_minus_cos_5 = max(valos_ertek_5 - ert_ktg_5, 0.0)
            ifrs5_merlegertek = min(kv_atsorolaskor, fv_minus_cos_5)
            ifrs5_ertekvesztes = max(kv_atsorolaskor - ifrs5_merlegertek, 0.0)

            m1, m2, m3 = st.columns(3)
            m1.metric("Időarányos ÉCS az átsorolásig", f"{idoaranyos_ecs:,.1f} M Ft")
            m2.metric("IFRS 5 értékvesztés (P&L)", f"{ifrs5_ertekvesztes:,.1f} M Ft")
            m3.metric("IFRS 5 mérlegérték (ÉCS leáll!)", f"{ifrs5_merlegertek:,.1f} M Ft")

            st.info("**IFRS 5.25 főszabály:** Az átsorolás napjától az eszközre **nem számolható el további értékcsökkenés**, és a forgóeszközök között elkülönítve kell bemutatni.")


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

