---

## 📌 Project Title

Drug inventory and supply chain tracking system

*A Web-Based Application for Efficient Pharmaceutical Stock Tracking and Management*

---

## ❗ Problem Statement

Pharmacies, hospital dispensaries, and small medical stores handle a large number of drugs daily, each with its own stock quantity, price, supplier, and expiry date. In most small-scale setups, this inventory is managed manually using paper registers or basic spreadsheets, which leads to several critical problems:

- **Stock-outs** occur because there is no automatic alert when a drug falls below the minimum required quantity, causing delays in patient care.
- **Expired medicines** go unnoticed due to the absence of a systematic expiry tracking mechanism, leading to financial losses and potential health hazards if administered to patients.
- **Data inaccuracy** is common with manual entry, making it difficult to trust the records for purchase decisions or audits.
- **No centralised access** means staff cannot quickly look up current stock levels, total inventory value, or supplier details without searching through physical records.
- **Ordering errors** happen when stock levels are not up to date, resulting in either over-ordering or under-ordering of medicines.

There is a clear need for a simple, reliable, and centralised digital system that automates these tasks, ensures data accuracy, and provides instant visibility into the inventory — without requiring expensive infrastructure or complex setup.

---

## 🎯 Project Objectives

1. **To develop a secure user authentication system** that allows pharmacy staff to register with their own username and password and log in securely, ensuring only authorised personnel can access the inventory data.

2. **To provide complete drug record management** by allowing users to add new drug entries, edit existing drug details (name, category, quantity, price, expiry date, and supplier), and delete records that are no longer required.

3. **To implement an automated low-stock alert system** that continuously monitors drug quantities and automatically flags any drug whose stock falls to or below a defined minimum threshold, helping staff take timely reorder decisions.

4. **To build an expiry date tracking module** that calculates the number of days remaining until each drug expires and classifies drugs as Expired, Expiring Soon (within 30 days), or OK — displayed with colour-coded visual indicators for quick identification.

5. **To display a real-time inventory summary dashboard** showing the total number of distinct drugs, total stock units available, total inventory value, and count of low-stock items — all updated automatically after every change.

6. **To enable drug ordering functionality** that allows users to place an order for a specific quantity of any drug, with the system automatically validating stock availability and deducting the ordered quantity from the current stock.

7. **To build the entire system using lightweight, open-source technologies** — Python (Flask), SQLite, HTML, CSS, and JavaScript — so that it can be set up and run on any standard computer without the need for expensive software, licences, or a separate database server.

8. **To design a clean, intuitive web interface** that requires minimal training for pharmacy staff to use effectively, with all key functions accessible from a single dashboard.
