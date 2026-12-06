import streamlit as st
import streamlit as st

# --- EGYSZERŰ JELSZAVAS VÉDELEM ---
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    pwd = st.text_input("Add meg a belépési jelszót:", type="password")
    if pwd == st.secrets["APP_PASSWORD"]:
        st.session_state.authenticated = True
        st.rerun()
    st.stop()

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
# TAB 4: DINAMIKUS 8 FELADATOS IFRS VIZSGAGENERÁTOR
# ------------------------------------------
with tab4:
    import random

    st.subheader("🎓 8 Feladatos Komplex IFRS Vizsgaszimulátor")
    st.markdown(
        "Minden vizsgasor **8 összetett számítási feladatból** áll (a teljes IFRS vizsgakövetelmény alapján). "
        "Kattints az **Új vizsgasor generálása** gombra a friss számokért, írd be az eredményeidet, majd kérd a **kiértékelést és a részletes megoldásokat**!"
    )

    c_v1, c_v2 = st.columns([2, 1])
    vizsga_verzio = c_v1.selectbox(
        "Válassz vizsgasort:",
        [
            "1. Vizsgasor (Teljes IFRS spektrum – Standard nehézség)",
            "2. Vizsgasor (Teljes IFRS spektrum – Változtatott paraméterek)",
            "3. Vizsgasor (Teljes IFRS spektrum – Haladó kombinációk)",
            "4. Vizsgasor (Teljes IFRS spektrum – Záróvizsga gyakorló)"
        ]
    )
    if c_v2.button("🎲 Új számok generálása a vizsgasorhoz", type="primary", use_container_width=True):
        st.session_state["exam_seed"] = random.randint(1, 100000)

    if "exam_seed" not in st.session_state:
        st.session_state["exam_seed"] = 42

    rng = random.Random(f"{vizsga_verzio}_{st.session_state['exam_seed']}")

    def general_8_feladat(r):
        feladatok = []

        # 1. FELADAT: IFRS 3 – Goodwill (Full Goodwill módszer)
        tulajdoni = r.choice([70, 75, 80, 85])
        sajat_toke = r.choice([1000, 1200, 1500, 2000])
        fv_tobblet = r.choice([200, 300, 400, 500])
        ina_fv = sajat_toke + fv_tobblet
        nci_fv = round(ina_fv * ((100 - tulajdoni) / 100.0) * 1.1, 0)
        goodwill_cel = r.choice([250, 320, 400, 480])
        vetelar = ina_fv + goodwill_cel - nci_fv
        tanacsadoi = r.choice([30, 45, 60])
        feladatok.append({
            "kod": "1. Feladat",
            "tema": "IFRS 3 – Üzleti kombinációk (Full Goodwill)",
            "szoveg": (
                f"Az Anyavállalat megszerezte a Leányvállalat részvényeinek **{tulajdoni}%-át** **{vetelar:,.0f} M Ft** vételárért. "
                f"A Leány könyv szerinti saját tőkéje **{sajat_toke:,.0f} M Ft**, egy ingatlan valós értéke pedig **{fv_tobblet:,.0f} M Ft-tal** meghaladta a könyv szerinti értékét. "
                f"A nem ellenőrző részesedést (NCI) akvizíciókori valós értéken (**{nci_fv:,.0f} M Ft**) értékelik. "
                f"Az akvizíciós tanácsadói díj **{tanacsadoi} M Ft** volt (már elszámolva)."
            ),
            "kerdes": "Mennyi a konszolidált Goodwill összege akvizíciókor (M Ft-ban)?",
            "helyes": float(goodwill_cel),
            "egyseg": "M Ft",
            "levezetes": (
                f"1. **Azonosítható nettó eszközök valós értéke (INA FV):** {sajat_toke:,.0f} + {fv_tobblet:,.0f} = **{ina_fv:,.0f} M Ft**.\n"
                f"2. **Tanácsadói díj ({tanacsadoi} M Ft):** Az IFRS 3.53 alapján azonnal P&L ráfordítás, nem része a Goodwillnek.\n"
                f"3. **Full Goodwill:** {vetelar:,.0f} (Vételár) + {nci_fv:,.0f} (NCI FV) − {ina_fv:,.0f} (INA FV) = **{goodwill_cel:,.0f} M Ft**."
            )
        })

        # 2. FELADAT: IFRS 10 – Upstream Intercompany készletnyereség
        anya_pct = r.choice([70, 75, 80, 90])
        bekerules = r.choice([120, 150, 200, 240])
        haszon = r.choice([40, 50, 60, 80])
        eladasi = bekerules + haszon
        raktaron_pct = r.choice([25, 40, 50, 60])
        nem_realizalt = haszon * (raktaron_pct / 100.0)
        anya_csokk = round(nem_realizalt * (anya_pct / 100.0), 1)
        feladatok.append({
            "kod": "2. Feladat",
            "tema": "IFRS 10 – Konszolidáció (Upstream készletnyereség)",
            "szoveg": (
                f"Az Anyavállalat **{anya_pct}%-ban** tulajdonosa a Leányvállalatnak. A Leány (**Upstream** ügyletben) **{eladasi} M Ft-ért** adott el árut az Anyának, "
                f"amelynek bekerülési értéke a Leánynál **{bekerules} M Ft** volt. A fordulónapon az árukészlet **{raktaron_pct}%-a** még az Anya raktárában található."
            ),
            "kerdes": "Mennyivel csökkenti a kiszűrés az Anyavállalat tulajdonosaira jutó eredményt (M Ft-ban)?",
            "helyes": float(anya_csokk),
            "egyseg": "M Ft",
            "levezetes": (
                f"1. **Teljes ügyleti nyereség:** {eladasi} − {bekerules} = **{haszon} M Ft**.\n"
                f"2. **Nem realizált készletnyereség ({raktaron_pct}%):** {haszon} × {raktaron_pct}% = **{nem_realizalt:.1f} M Ft**.\n"
                f"3. **Upstream megosztás (Anya {anya_pct}%):** {nem_realizalt:.1f} × {anya_pct}% = **{anya_csokk:.1f} M Ft**."
            )
        })

        # 3. FELADAT: IAS 16 & IAS 36 – Átértékelt ingatlan értékvesztése
        oci_egy = r.choice([80, 100, 120, 150])
        kv_ev_vegen = r.choice([700, 760, 800, 900])
        ossz_veszt = oci_egy + r.choice([30, 40, 50, 70])
        megterulo = kv_ev_vegen - ossz_veszt
        pl_veszt = ossz_veszt - oci_egy
        feladatok.append({
            "kod": "3. Feladat",
            "tema": "IAS 16 & IAS 36 – Átértékelt eszköz értékvesztése",
            "szoveg": (
                f"Egy átértékelési modellben nyilvántartott irodaház könyv szerinti értéke a tárgyévi ÉCS elszámolása után **{kv_ev_vegen} M Ft**, "
                f"a hozzá kapcsolódó OCI átértékelési tartalék egyenlege pedig **{oci_egy} M Ft**. A fordulónapon az ingatlan megtérülő értéke **{megterulo} M Ft-ra** csökken."
            ),
            "kerdes": "Mekkora összegű értékvesztés terheli a tárgyévi eredménykimutatást (P&L) (M Ft-ban)?",
            "helyes": float(pl_veszt),
            "egyseg": "M Ft",
            "levezetes": (
                f"1. **Teljes értékvesztés:** {kv_ev_vegen} − {megterulo} = **{ossz_veszt} M Ft**.\n"
                f"2. **IAS 36.60 szabály:** Először az OCI átértékelési tartalékot kell nullázni (**{oci_egy} M Ft**), és csak a fennmaradó rész (**{ossz_veszt} − {oci_egy} = {pl_veszt} M Ft**) kerül a P&L-be."
            )
        })

        # 4. FELADAT: IFRS 16 – Lízingkötelezettség és 2. évi kamat
        liz_dij = r.choice([80, 100, 120, 150])
        liz_kamat = r.choice([6, 8, 10])
        liz_ev = r.choice([4, 5])
        r_l = liz_kamat / 100.0
        pv_1 = sum(liz_dij / ((1 + r_l) ** t) for t in range(1, liz_ev + 1))
        kamat_1 = pv_1 * r_l
        zaro_1 = pv_1 - (liz_dij - kamat_1)
        kamat_2 = round(zaro_1 * r_l, 1)
        feladatok.append({
            "kod": "4. Feladat",
            "tema": "IFRS 16 – Lízingkötelezettség és 2. évi kamatráfordítás",
            "szoveg": (
                f"Egy vállalat 20X1.01.01-jén **{liz_ev} éves** lízingszerződést köt. Az éves lízingdíj **{liz_dij} M Ft** (minden év végén, utólag fizetendő). "
                f"Az inkrementális hitelkamatláb **{liz_kamat}%** (kezdő lízingkötelezettség PV = **{pv_1:,.2f} M Ft**)."
            ),
            "kerdes": "Mennyi a 2. évben (20X2-ben) elszámolandó kamatráfordítás összege (M Ft-ban, 1 tizedesre kerekítve)?",
            "helyes": float(kamat_2),
            "egyseg": "M Ft",
            "levezetes": (
                f"1. **1. évi kamat ({liz_kamat}%):** {pv_1:,.2f} × {liz_kamat}% = **{kamat_1:,.2f} M Ft**.\n"
                f"2. **1. évi tőketörlesztés:** {liz_dij} − {kamat_1:,.2f} = **{(liz_dij - kamat_1):,.2f} M Ft**.\n"
                f"3. **Záró kötelezettség 1. év végén:** {pv_1:,.2f} − {(liz_dij - kamat_1):,.2f} = **{zaro_1:,.2f} M Ft**.\n"
                f"4. **2. évi kamat:** {zaro_1:,.2f} × {liz_kamat}% = **{kamat_2:.1f} M Ft**."
            )
        })
        # 5. FELADAT: IAS 23 – Hitelfelvételi költségek aktiválása leállással
        hitel_osszeg = r.choice([400, 600, 800, 1000])
        hitel_kamat = r.choice([6, 8, 9, 10])
        ossz_ho = r.choice([8, 9, 10])
        leallas_ho = r.choice([1, 2, 3])
        akt_ho = ossz_ho - leallas_ho
        akt_kamat = round(hitel_osszeg * (hitel_kamat / 100.0) * (akt_ho / 12.0), 1)
        feladatok.append({
            "kod": "5. Feladat",
            "tema": "IAS 23 – Hitelfelvételi költségek aktiválása",
            "szoveg": (
                f"Egy cég új üzemcsarnok építéséhez felvett **{hitel_osszeg} M Ft** célhitelt évi **{hitel_kamat}%-os** kamatra. "
                f"A kivitelezés összesen **{ossz_ho} hónapig** tartott a használatbavételig, de ebből **{leallas_ho} hónapig** hatósági engedélyezési vita miatt teljesen állt a munka."
            ),
            "kerdes": "Mennyi hitelkamatot lehet aktiválni a beruházás bekerülési értékében (M Ft-ban, 1 tizedesre kerekítve)?",
            "helyes": float(akt_kamat),
            "egyseg": "M Ft",
            "levezetes": (
                f"1. **Aktiválható hónapok száma (IAS 23.20):** {ossz_ho} − {leallas_ho} (rendkívüli leállás) = **{akt_ho} hónap**.\n"
                f"2. **Aktivált kamat:** {hitel_osszeg} M Ft × {hitel_kamat}% × ({akt_ho} / 12) = **{akt_kamat:.1f} M Ft**."
            )
        })

        # 6. FELADAT: IAS 12 – Halasztott adókötelezettség (DTL)
        gep_bek = r.choice([400, 500, 600, 800])
        ifrs_ev = r.choice([4, 5, 8])
        ado_ev = 2
        ado_kulcs = r.choice([9, 10, 15])
        kv_1ev = gep_bek - (gep_bek / ifrs_ev)
        adoalap_1ev = gep_bek - (gep_bek / ado_ev)
        dtl_1ev = round((kv_1ev - adoalap_1ev) * (ado_kulcs / 100.0), 1)
        feladatok.append({
            "kod": "6. Feladat",
            "tema": "IAS 12 – Halasztott adókötelezettség (DTL)",
            "szoveg": (
                f"Egy gép bekerülési értéke **{gep_bek} M Ft**. Az IFRS szerinti hasznos élettartam **{ifrs_ev} év** (lineáris), "
                f"míg az adótörvény szerint **{ado_ev} év** alatt (évi 50%-kal) írható le. A társasági adókulcs **{ado_kulcs}%**."
            ),
            "kerdes": "Mennyi a halasztott adókötelezettség (DTL) záró egyenlege az 1. év végén (M Ft-ban, 1 tizedesre kerekítve)?",
            "helyes": float(dtl_1ev),
            "egyseg": "M Ft",
            "levezetes": (
                f"1. **IFRS könyv szerinti érték az 1. év végén:** {gep_bek} − {gep_bek/ifrs_ev:.1f} = **{kv_1ev:.1f} M Ft**.\n"
                f"2. **Adóalap az 1. év végén:** {gep_bek} − {gep_bek/ado_ev:.1f} = **{adoalap_1ev:.1f} M Ft**.\n"
                f"3. **Adóköteles átmeneti különbözet:** {kv_1ev:.1f} − {adoalap_1ev:.1f} = **{(kv_1ev - adoalap_1ev):.1f} M Ft**.\n"
                f"4. **DTL ({ado_kulcs}%):** {(kv_1ev - adoalap_1ev):.1f} × {ado_kulcs}% = **{dtl_1ev:.1f} M Ft**."
            )
        })

        # 7. FELADAT: IFRS 15 – Tranzakciós ár allokációja (SSP)
        ssp_licenc = r.choice([300, 400, 450, 500])
        ssp_tamogatas = r.choice([100, 150, 200])
        ossz_ssp = ssp_licenc + ssp_tamogatas
        csomag_ar = round(ossz_ssp * 0.8, 0)
        allokalt_lic = csomag_ar * (ssp_licenc / ossz_ssp)
        allokalt_tam = csomag_ar * (ssp_tamogatas / ossz_ssp)
        targyevi_bev = round(allokalt_lic + (allokalt_tam / 4.0), 1)
        feladatok.append({
            "kod": "7. Feladat",
            "tema": "IFRS 15 – Bevétel-elszámolás és SSP allokáció",
            "szoveg": (
                f"Egy szoftvercég **{csomag_ar:,.0f} eFt-os** csomagáron értékesít egy licencet (átadáskor teljesül, önálló ár SSP: **{ssp_licenc} eFt**) "
                f"és egy **2 éves** támogatási szolgáltatást (időben teljesül, SSP: **{ssp_tamogatas} eFt**). A szerződés **20X1. július 1-jén** lép életbe."
            ),
            "kerdes": "Mennyi bevételt számolhat el a cég összesen a 20X1. üzleti évben (eFt-ban, 1 tizedesre kerekítve)?",
            "helyes": float(targyevi_bev),
            "egyseg": "eFt",
            "levezetes": (
                f"1. **Összes SSP:** {ssp_licenc} + {ssp_tamogatas} = **{ossz_ssp} eFt**.\n"
                f"2. **Allokált licenc ár (100%-ban 20X1-es bevétel):** {csomag_ar:,.0f} × ({ssp_licenc}/{ossz_ssp}) = **{allokalt_lic:.1f} eFt**.\n"
                f"3. **Allokált 2 éves támogatás:** {csomag_ar:,.0f} × ({ssp_tamogatas}/{ossz_ssp}) = **{allokalt_tam:.1f} eFt** → 20X1-re (fél év = 1/4 rész): **{(allokalt_tam/4.0):.1f} eFt**.\n"
                f"4. **Összes 20X1. évi bevétel:** {allokalt_lic:.1f} + {(allokalt_tam/4.0):.1f} = **{targyevi_bev:.1f} eFt**."
            )
        })

        # 8. FELADAT: IFRS 9 – Várható hitelezési veszteség (ECL)
        ead_osszeg = r.choice([800, 1000, 1200, 1500])
        lifetime_pd = r.choice([10, 12, 15, 20])
        lgd_szazalek = r.choice([35, 40, 45, 50])
        ecl_ertek = round(ead_osszeg * (lifetime_pd / 100.0) * (lgd_szazalek / 100.0), 1)
        feladatok.append({
            "kod": "8. Feladat",
            "tema": "IFRS 9 – Várható hitelezési veszteség (ECL – Stage 2)",
            "szoveg": (
                f"Egy vállalat **{ead_osszeg} M Ft-os** pénzügyi eszközének hitelkockázata jelentősen megnőtt a fordulónapra (**Stage 2** kategóriába sorolva). "
                f"A 12 hónapos PD **3%**, a teljes élettartamra vetített (Lifetime) PD **{lifetime_pd}%**, a nemteljesítéskori veszteségráta (LGD) pedig **{lgd_szazalek}%**."
            ),
            "kerdes": "Mennyi várható hitelezési veszteséget (ECL) kell elszámolni a fordulónapon az IFRS 9 szerint (M Ft-ban, 1 tizedesre kerekítve)?",
            "helyes": float(ecl_ertek),
            "egyseg": "M Ft",
            "levezetes": (
                f"Stage 2 kategóriában a teljes élettartamra vetített (Lifetime) ECL-t kell elszámolni: "
                f"**{ead_osszeg} M Ft (EAD) × {lifetime_pd}% (Lifetime PD) × {lgd_szazalek}% (LGD) = {ecl_ertek:.1f} M Ft**."
            )
        })

        return feladatok

    aktualis_sor = general_8_feladat(rng)
    st.markdown("---")

    # --- BEÉPÍTETT IFRS PISZKOZAT-SZÁMOLÓGÉP (SCRATCHPAD) ---
    with st.expander("🧮 Beépített IFRS Piszkozat-Számológép (Excel-szerű képletkiértékelő & PV)", expanded=True):
        sc1, sc2 = st.columns([1.4, 1])

        with sc1:
            keplet = st.text_input(
                "Írj be bármilyen matematikai képletet (pl. (2400 + 620) - (1500 + 300) vagy 257.71 * 0.08):",
                placeholder="Pl.: (200 - 150) * 0.40 * 0.80",
                key="scratchpad_input"
            )
            if keplet:
                try:
                    # Biztonságos matematikai kiértékelés (vessző cseréje pontra, ^ cseréje **-ra)
                    tiszta_keplet = keplet.replace(",", ".").replace("^", "**")
                    engedelyezett = set("0123456789+-*/(). ")
                    if all(c in engedelyezett for c in tiszta_keplet):
                        eredmeny = eval(tiszta_keplet)
                        st.success(f"**Eredmény:** `{eredmeny:,.4f}`  *(kerekítve 1 tizedesre: **{eredmeny:.1f}**)*")
                        if "calc_history" not in st.session_state:
                            st.session_state["calc_history"] = []
                        bejegyzes = f"{keplet} = {eredmeny:.2f}"
                        if not st.session_state["calc_history"] or st.session_state["calc_history"][0] != bejegyzes:
                            st.session_state["calc_history"].insert(0, bejegyzes)
                    else:
                        st.error("Csak számokat és matematikai műveleteket (+, -, *, /, zárójelek, hatványozás) használj!")
                except Exception:
                    st.warning("Hibás képletformátum – ellenőrizd a zárójeleket!")

            if st.session_state.get("calc_history"):
                st.caption("🕒 **Utolsó számításaid (piszkozat):** " + "  |  ".join(st.session_state["calc_history"][:4]))

        with sc2:
            st.markdown("**⚡ Gyors Jelenérték (PV) segéd:**")
            pv_c1, pv_c2, pv_c3 = st.columns(3)
            pv_cf = pv_c1.number_input("Összeg:", 0.0, 100000.0, 100.0, step=10.0, key="pv_cf")
            pv_r = pv_c2.number_input("Kamat (%):", 0.1, 30.0, 8.0, step=0.5, key="pv_r")
            pv_n = pv_c3.number_input("Év (n):", 1, 30, 3, step=1, key="pv_n")
            pv_tip = st.radio("Típus:", ["Egyszeri összeg PV", "Éves annuitás PV (utólagos)"], horizontal=True, key="pv_tip")

            r_dec = pv_r / 100.0
            if "Egyszeri" in pv_tip:
                pv_res = pv_cf / ((1 + r_dec) ** pv_n)
            else:
                pv_res = sum(pv_cf / ((1 + r_dec) ** t) for t in range(1, int(pv_n) + 1))
            st.info(f"**Jelenérték (PV):** `{pv_res:,.2f}`")

    valaszok_dict = {}
    for f in aktualis_sor:
        st.markdown(f"### {f['kod']} – *{f['tema']}*")
        st.write(f["szoveg"])
        st.markdown(f"**❓ Kérdés:** {f['kerdes']}")
        valaszok_dict[f["kod"]] = st.number_input(
            f"Válaszod ({f['egyseg']}):",
            value=0.0,
            step=0.5,
            key=f"dyn_{vizsga_verzio}_{st.session_state['exam_seed']}_{f['kod']}"
        )
        st.markdown("---")

    if st.button("📝 Vizsga beadása, kiértékelés és megoldások", type="primary"):
        osszes_p = len(aktualis_sor)
        elert_p = sum(1 for f in aktualis_sor if abs(valaszok_dict[f["kod"]] - f["helyes"]) <= 0.25)
        szazalek = (elert_p / osszes_p) * 100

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

        st.markdown("## 📊 Vizsgaeredmény és Értékelés")
        m1, m2, m3 = st.columns(3)
        m1.metric("Elért pontszám", f"{elert_p} / {osszes_p} pont")
        m2.metric("Százalékos eredmény", f"{szazalek:.0f}%")
        m3.metric("Érdemjegy", jegy)

        if szazalek >= 50:
            st.success("Sikeres vizsga! Alább találod minden feladat részletes levezetését.")
        else:
            st.error("A vizsga most nem érte el az 50%-os minimumot. Nézd át a levezetéseket és generálj új számokat!")

        st.markdown("### 📖 Részletes Megoldókulcs és Levezetés")
        for f in aktualis_sor:
            u_ans = valaszok_dict[f["kod"]]
            h_ans = f["helyes"]
            jo_e = abs(u_ans - h_ans) <= 0.25
            ikon = "✅" if jo_e else "❌"
            with st.expander(f"{ikon} {f['kod']} ({f['tema']}) – Helyes: {h_ans} {f['egyseg']} | Te válaszod: {u_ans}", expanded=not jo_e):
                st.markdown(f["levezetes"])


