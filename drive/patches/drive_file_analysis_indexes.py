import frappe


def execute():
    if not frappe.db.has_table("Drive File Analysis"):
        return

    table = "`tabDrive File Analysis`"
    indexes = [
        ("idx_dfa_drive_file", "drive_file"),
        ("idx_dfa_content_hash", "content_hash"),
        ("idx_dfa_file_category", "file_category"),
        ("idx_dfa_extraction_status", "extraction_status"),
        ("idx_dfa_language", "language"),
        ("idx_dfa_extracted_on", "extracted_on"),
    ]
    for idx_name, column in indexes:
        exists = frappe.db.sql(
            f"SHOW INDEX FROM {table} WHERE Key_name = %s",
            (idx_name,),
        )
        if not exists:
            frappe.db.sql_ddl(f"ALTER TABLE {table} ADD INDEX {idx_name} (`{column}`)")
