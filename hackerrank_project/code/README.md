# Multi-Domain Support Triage Agent

## 📌 Overview

This project implements a terminal-based Support Triage Agent that processes support tickets across multiple domains (HackerRank, Claude, Visa).

The system classifies issues, retrieves relevant documentation from a local support corpus, evaluates risk, and generates safe, grounded responses.

---

## ⚙️ Features

* Rule-based request classification
* Product area detection (HackerRank, Claude, Visa)
* TF-IDF based document retrieval
* Safety-aware escalation system
* Grounded response generation (no hallucination)
* Logging and explainability for each decision

---

## 🧠 Approach

### 1. Classification

* Uses keyword-based rules to classify:

  * request_type: product_issue, bug, feature_request, invalid
  * product_area: HackerRank, Claude, Visa

### 2. Retrieval

* Support documents are stored locally in the `data/` directory
* Documents are chunked and vectorized using TF-IDF
* Cosine similarity is used to retrieve the most relevant chunks

### 3. Safety & Escalation

The system escalates issues when:

* Fraud or unauthorized activity is detected
* Billing disputes occur
* Security-related concerns (e.g., account compromise)
* Low confidence in retrieved results
* No relevant documentation is found

### 4. Response Generation

* Responses are generated strictly from retrieved documents
* No external knowledge or hallucinated content is used
* Escalated cases return a safe fallback response

---

## ▶️ How to Run

```bash
python main.py
```

---

## 📂 Project Structure

```
code/
  classifier.py
  retriever.py
  safety.py
  responder.py
  utils.py

main.py
```

---

## 📄 Output Files

* `output.csv` → Final triage results
* `log.txt` → Detailed reasoning for each ticket

---

## ⚠️ Constraints Followed

* Only used the provided support corpus
* No external APIs or AI models used for answering
* No hallucinated responses
* Safe escalation for sensitive cases

---

## 🚀 Summary

This system provides a reliable, explainable, and safe approach to automated support triage using retrieval-based methods and rule-based logic.
