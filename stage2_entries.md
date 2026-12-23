# Stage 2 Entries — Master Data Import

**Last Updated:** 2026-12-22  
**Stage Status:** Completed (with audit findings) | **Source:** `Parasan Masters.xlsx` → `bulk_upload/*.csv`

---

## 1. Verified Imported Records in `assess.localhost`

| Sequence | DocType | Source CSV | Count | Key Identifiers / Details | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Item Group** | `01_Item_Group.csv` | 3+ | `Raw Material`, `Finished Goods`, `Spares` | Imported |
| 2 | **Designation** | `02_Designation.csv` | 4 | `Sales Engineer`, `Accountant`, `Production Supervisor`, `Store Keeper` | Imported |
| 3 | **Payment Terms Template** | `03_Payment_Terms_Template.csv` | 4 | `Net 15`, `Net 30`, `Net 45`, etc. | Imported |
| 4 | **Warehouse** | `04_Warehouse.csv` | 9 (4 custom) | `Raw Material Store - PMPL`, `Shop Floor - PMPL`, `Finished Goods Store - PMPL`, `Chennai Depot - PMPL` | Imported |
| 5 | **Employee** | `05_Employee.csv` | 4 | `PM-E01` (Karthik → `karthik@parasanmachineries.in`), `PM-E02` (Divya → `divya@parasanmachineries.in`), `PM-E03` (Murugan → `murugan@parasanmachineries.in`), `PM-E04` (Fathima → `fathima@parasanmachineries.in`) | Imported & Linked (`WI-05` Resolved) |
| 6 | **Item** | `06_Item.csv` | 11 | 7 RM (`RM-SHT-304`, `RM-MTR-2HP`, `RM-GBX-030`, `RM-BRG-6205`, `RM-BLT-500`, `RM-PNT-EPX`, `RM-FST-KIT`), 2 FG (`FG-MIX-100`, `FG-CNV-030`), 2 Spares (`SP-SEAL-KIT`, `SP-VFD-2HP`) | Imported |
| 7 | **Item Price** | `07_Item_Price.csv` | 4 | `FG-MIX-100` (`₹64,000`), `FG-CNV-030` (`₹52,000`), `SP-SEAL-KIT` (`₹1,700`), `SP-VFD-2HP` (`₹13,500`) on `Standard Selling` | Imported |
| 8 | **Customer** | `08_Customer.csv` | 8 | `Cauvery Agro`, `Sahya Nutrients`, `Sri Vari`, `Al Noor` (USD), `Malabar Spice`, `Deccan Bakes`, `Thenmozhi`, `Counter Sales` (`customer_primary_address` linked per **WI-10**) | Imported & Linked |
| 9 | **Supplier** | `09_Supplier.csv` | 10 | `Kovai Steel`, `Nilgiri Steel`, `Bhavani Metals`, `Vindhya Motors`, `Nordhafen` (EUR), `Arul Bearings`, `Adv. R. Meenakshi`, `CloudDraft` (USD), `Selvam Roadways`, `Blue Harbour` | Imported |
| 10 | **Address** | `10_Address_Customers_and_Suppliers.csv` | 18 | Billing/Shipping addresses for all Customers & Suppliers | Imported |
| 11 | **Contact** | `11_Contact_Customers.csv` | 17 | Contacts for Customers & Suppliers | Imported |
| 12 | **Workstation** | `12_Workstation.csv` | 1 | `Shop Floor Assembly` (`hour_rate = 450.0`) | Imported |
| 13 | **Operation** | `13_Operation.csv` | 1 | `Machine Assembly and Finishing` (`Shop Floor Assembly`) | Imported |
| 14 | **BOM** | `14_BOM.csv` | 2 | `BOM-FG-MIX-100-001` (6 hrs, `₹2,700` op cost), `BOM-FG-CNV-030-001` (4 hrs, `₹1,800` op cost) | Imported & Submitted (`docstatus=1`) |
| 15 | **UTM Source** | `15_UTM_Source_or_Lead_Source.csv` | 5 | Expo, Website, Reference, Phone call, etc. | Imported |
| 16 | **Lead** | `16_Lead_Enquiries.csv` | 5 | `CRM-LEAD-2026-00001`..`00005` (`GreenHarvest`, `Kongu Masala`, `Blue Lotus`, `Vetri Feeds`, `Aruvi Ayurveda`) | Imported |
