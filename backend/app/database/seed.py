from app.database.database import get_connection, init_db


DEMO_SOURCE = "DEMO DATA - REPLACE WITH VERIFIED OFFICIAL SOURCE"
DEMO_URL = "https://www.bis.gov.in/"
VERIFIED = "2026-08-28"


def seed_demo_data() -> None:
    init_db()
    with get_connection() as conn:
        conn.execute("DELETE FROM standards")
        conn.execute("DELETE FROM qco_entries")
        conn.execute("DELETE FROM faqs")
        conn.execute("DELETE FROM schemes")
        conn.execute("DELETE FROM hallmarking")
        conn.execute("DELETE FROM vector_chunks")
        conn.execute("DELETE FROM response_cache")
        conn.execute("DELETE FROM query_events")
        conn.execute(
            """
            DELETE FROM sqlite_sequence
            WHERE name IN ('standards', 'qco_entries', 'faqs', 'schemes', 'hallmarking', 'vector_chunks', 'response_cache', 'query_events')
            """
        )

        standards = [
            ("IS 302-2-15", "Safety of household and similar electrical appliances - Part 2-15: Particular requirements for appliances for heating liquids", "Covers safety requirements for household appliances used for heating liquids, such as kettles, when within the standard scope.", "Electrical appliances", "Active", 2009, "IS 302-1", DEMO_SOURCE, DEMO_URL, VERIFIED, "Demo record for SIH prototype; verify against official BIS catalogue before production use."),
            ("IS 383", "Coarse and fine aggregate for concrete - Specification", "Covers requirements for aggregates used in concrete.", "Civil engineering", "Active", 2016, "", DEMO_SOURCE, DEMO_URL, VERIFIED, "Demo record."),
            ("IS 269", "Ordinary Portland cement, 33 grade - Specification", "Covers requirements for 33 grade ordinary Portland cement.", "Cement", "Active", 2015, "", DEMO_SOURCE, DEMO_URL, VERIFIED, "Demo record."),
            ("IS 302-1", "Safety of household and similar electrical appliances - General requirements", "General safety requirements for household and similar electrical appliances.", "Electrical appliances", "Active", 2008, "IS 302-2 series", DEMO_SOURCE, DEMO_URL, VERIFIED, "Demo record."),
        ]
        conn.executemany(
            """
            INSERT INTO standards (standard_number, title, scope, category, status, year, related_standards, source_name, source_url, last_verified, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            standards,
        )

        qcos = [
            ("Electrical appliances", "Household electric kettle / appliance for heating liquids", "IS 302-2-15", "Demo Electrical Appliances Quality Control Order entry", "Government of India / BIS", "Needs verification", None, DEMO_URL, VERIFIED),
            ("Cement", "Ordinary Portland cement", "IS 269", "Demo Cement Quality Control Order entry", "Government of India / BIS", "Needs verification", None, DEMO_URL, VERIFIED),
        ]
        conn.executemany(
            """
            INSERT INTO qco_entries (product_category, product_description, standard_number, qco_title, issuing_authority, mandatory, effective_date, source_url, last_verified)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            qcos,
        )

        faqs = [
            ("How do I get BIS certification?", "BIS certification route depends on the product and scheme. Common schemes include product certification (ISI mark), CRS for notified electronics/IT goods, FMCS for foreign manufacturers, and hallmarking for precious metal articles. Use verified product and scheme data before acting.", "certification", DEMO_SOURCE, DEMO_URL, VERIFIED),
            ("What is HUID?", "HUID means Hallmark Unique Identification. It is associated with hallmarked jewellery and helps consumers verify hallmarking details through BIS-supported channels.", "hallmarking", DEMO_SOURCE, DEMO_URL, VERIFIED),
            ("How can a consumer complain about a BIS marked product?", "Consumers should use official BIS consumer grievance or complaint channels and include product details, mark/licence details if available, seller information, and supporting evidence.", "consumer", DEMO_SOURCE, DEMO_URL, VERIFIED),
        ]
        conn.executemany(
            """
            INSERT INTO faqs (question, answer, category, source_name, source_url, last_verified)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            faqs,
        )

        schemes = [
            ("ISI/Product Certification", "Scheme for certification of products against Indian Standards where applicable.", "Manufacturers of products covered by relevant standards and scheme requirements.", "Identify applicable standard, verify scheme/QCO applicability, apply through official BIS process, undergo assessment/testing as required, and maintain licence conditions.", DEMO_URL, VERIFIED),
            ("CRS", "Compulsory Registration Scheme for specified notified goods.", "Manufacturers of notified products under CRS.", "Confirm notification coverage and standard, test through recognized labs where required, submit application through official process.", DEMO_URL, VERIFIED),
            ("FMCS", "Foreign Manufacturers Certification Scheme for overseas manufacturers seeking BIS certification.", "Foreign manufacturers whose products require BIS certification.", "Use official BIS FMCS procedure and verified product standard data.", DEMO_URL, VERIFIED),
        ]
        conn.executemany(
            """
            INSERT INTO schemes (scheme_name, description, eligibility, process, source_url, last_verified)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            schemes,
        )

        hallmarking = [
            ("HUID verification", "For a hallmarked gold article, look for hallmarking information including BIS mark, purity/fineness, and HUID. Verify details using official BIS-supported verification channels before relying on the article's authenticity.", DEMO_URL, VERIFIED),
            ("Gold jewellery hallmark", "Hallmarking helps consumers identify jewellery that has been assessed against relevant purity and hallmarking requirements. Always verify HUID through official channels.", DEMO_URL, VERIFIED),
        ]
        conn.executemany(
            "INSERT INTO hallmarking (topic, content, source_url, last_verified) VALUES (?, ?, ?, ?)",
            hallmarking,
        )
        conn.commit()


if __name__ == "__main__":
    seed_demo_data()
