import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import pandas as pd
import streamlit as st
from sqlalchemy.orm import Session

from app.core.database import SessionLocal, init_db
from app.models.invoice import Invoice, InvoiceStatus
from app.services.export import invoices_to_dataframe, export_to_csv, export_to_excel, rename_for_display
from app.services.pipeline import run_extraction_pipeline
from app.services.file_utils import compute_file_hash
from app.services.deduplication import find_duplicate_by_hash
from app.dashboard.i18n import t

st.set_page_config(page_title="InvoiceFlow", page_icon="📄", layout="wide")

init_db()


def get_db() -> Session:
    return SessionLocal()


if "lang" not in st.session_state:
    st.session_state.lang = "zh"

st.sidebar.title("📄 InvoiceFlow")
lang_label = st.sidebar.radio("语言 / Language", ["中文", "English"], index=0 if st.session_state.lang == "zh" else 1)
st.session_state.lang = "zh" if lang_label == "中文" else "en"
lang = st.session_state.lang

page_options = [t("nav_upload", lang), t("nav_review", lang), t("nav_stats", lang)]
page = st.sidebar.radio(t("nav_title", lang), page_options)


if page == t("nav_upload", lang):
    st.title(t("page_upload_title", lang))
    st.write(t("page_upload_hint", lang))

    uploaded = st.file_uploader(t("choose_file", lang), type=["pdf", "png", "jpg", "jpeg", "tiff"])
    if uploaded is not None:
        save_dir = Path("uploads")
        save_dir.mkdir(exist_ok=True)
        file_path = save_dir / uploaded.name
        with open(file_path, "wb") as f:
            f.write(uploaded.getbuffer())

        db = get_db()
        try:
            file_hash = compute_file_hash(file_path)
            existing = find_duplicate_by_hash(db, file_hash)
            if existing:
                st.warning(t("file_exists", lang, id=existing.id))
            else:
                from app.models.invoice import Invoice
                ext = Path(uploaded.name).suffix.lower()
                inv = Invoice(
                    file_name=uploaded.name,
                    file_path=str(file_path),
                    file_hash=file_hash,
                    file_type=ext,
                    status=InvoiceStatus.PENDING,
                )
                db.add(inv)
                db.commit()
                db.refresh(inv)
                run_extraction_pipeline(db, inv)
                st.success(t("upload_success", lang, id=inv.id, status=inv.status.value))
                st.json({
                    t("f_invoice_no", lang): inv.invoice_no,
                    t("f_vendor", lang): inv.vendor_name,
                    t("f_date", lang): str(inv.invoice_date),
                    t("f_total", lang): inv.total_amount,
                    t("f_tax", lang): inv.tax_amount,
                    t("f_confidence", lang): inv.confidence,
                })
        finally:
            db.close()


elif page == t("nav_review", lang):
    st.title(t("page_review_title", lang))
    db = get_db()
    try:
        all_option = t("filter_all", lang)
        status_options = [all_option, "valid", "pending", "duplicate", "error"]
        status_filter = st.selectbox(t("filter_status", lang), status_options)
        query = db.query(Invoice).order_by(Invoice.created_at.desc())
        if status_filter != all_option:
            query = query.filter(Invoice.status == InvoiceStatus(status_filter))
        invoices = query.all()

        if not invoices:
            st.info(t("no_records", lang))
        else:
            st.write(t("total_records", lang, n=len(invoices)))
            for inv in invoices:
                inv_label = inv.invoice_no or t("unrecognized", lang)
                vendor_label = inv.vendor_name or t("unknown_vendor", lang)
                with st.expander(f"#{inv.id} | {inv_label} | {vendor_label} | {inv.status.value}", key=f"expander_{inv.id}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**{t('f_file_name', lang)}**: {inv.file_name}")
                        st.write(f"**{t('f_invoice_no', lang)}**: {inv.invoice_no}")
                        st.write(f"**{t('f_vendor', lang)}**: {inv.vendor_name}")
                        st.write(f"**{t('f_invoice_date', lang)}**: {inv.invoice_date}")
                        st.write(f"**{t('f_due_date', lang)}**: {inv.due_date}")
                    with col2:
                        st.write(f"**{t('f_total', lang)}**: {inv.currency} {inv.total_amount}")
                        st.write(f"**{t('f_tax', lang)}**: {inv.tax_amount}")
                        st.write(f"**{t('f_confidence', lang)}**: {inv.confidence}")
                        st.write(f"**{t('f_status', lang)}**: {inv.status.value}")
                        st.write(f"**{t('f_uploaded_at', lang)}**: {inv.created_at}")
                    if inv.raw_text:
                        st.text_area(t("ocr_raw", lang), inv.raw_text, height=150, key=f"raw_text_{inv.id}")

        st.divider()
        st.subheader(t("export_section", lang))
        col_csv, col_xlsx = st.columns(2)
        df = invoices_to_dataframe(db, None if status_filter == all_option else status_filter)
        with col_csv:
            st.download_button(t("btn_csv", lang), export_to_csv(df, lang), "invoices.csv", "text/csv")
        with col_xlsx:
            st.download_button(t("btn_excel", lang), export_to_excel(df, lang), "invoices.xlsx",
                               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    finally:
        db.close()


elif page == t("nav_stats", lang):
    st.title(t("page_stats_title", lang))
    db = get_db()
    try:
        df = invoices_to_dataframe(db)
        if df.empty:
            st.info(t("no_data", lang))
        else:
            col1, col2, col3, col4 = st.columns(4)
            col1.metric(t("metric_total", lang), len(df))
            col2.metric(t("metric_valid", lang), len(df[df["status"] == "valid"]))
            col3.metric(t("metric_duplicate", lang), len(df[df["status"] == "duplicate"]))
            col4.metric(t("metric_error", lang), len(df[df["status"] == "error"]))

            st.subheader(t("chart_trend", lang))
            df_chart = df.copy()
            df_chart["invoice_date"] = pd.to_datetime(df_chart["invoice_date"], errors="coerce")
            df_chart = df_chart.dropna(subset=["invoice_date", "total_amount"])
            if not df_chart.empty:
                chart_data = df_chart.groupby(df_chart["invoice_date"].dt.to_period("M"))["total_amount"].sum().reset_index()
                chart_data["invoice_date"] = chart_data["invoice_date"].astype(str)
                st.bar_chart(chart_data.set_index("invoice_date"))
            else:
                st.info(t("no_valid_data", lang))

            st.subheader(t("chart_vendor", lang))
            vendor_counts = df["vendor_name"].value_counts()
            st.bar_chart(vendor_counts)

            st.subheader(t("chart_confidence", lang))
            display_df = rename_for_display(df[["id", "invoice_no", "vendor_name", "total_amount", "status", "confidence"]], lang)
            st.dataframe(display_df, width="stretch")
    finally:
        db.close()