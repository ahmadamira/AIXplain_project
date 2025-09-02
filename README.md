# Multi-Agent RAG System for Government Regulation Search

## 📌 Overview

This project implements a **Multi-Agent Retrieval-Augmented Generation (RAG) system** designed to help users query and extract insights from **government regulations, compliance policies, and public health guidelines**.

The system supports **document ingestion**, **external API integration**, and **tool-based reasoning** to provide clear, structured answers to regulatory questions. It can also connect with third-party tools for updates, reminders, or further actions.

---

## 🚀 Features

* **Multi-Agent RAG Pipeline**: Agents collaborate to process queries, retrieve context, and generate structured answers.
* **Data Ingestion**: Supports uploading datasets (PDF/CSV) or scraping from public websites.
* **Vector Indexing**: Creates embeddings and indexes for efficient retrieval of unstructured policy documents.
* **External API Integration**:

  * **Federal Register API**

* **Tool Integration**:

  * Marketplace tools (aiXplain SDK)
  * Custom Python tool for preprocessing
* **UI/CLI Support**: Simple interface for interaction using streamlit.
* **Agent Examples**:

  * *User*: “What is the territorial scope of GDPR?”
  * *Agent*: “The territorial scope of the General Data Protection Regulation (GDPR) is outlined in Article 3. It applies to the processing of personal data in the context of the activities of an establishment of a controller or a processor within the European Union (EU), regardless of whether the processing occurs within the EU or outside of it. Furthermore, GDPR also applies to the processing of personal data of individuals located in the EU by a controller or processor that is not established in the EU, particularly when the processing activities are related to offering goods or services to these individuals or monitoring their behavior within the EU.

For more detailed information, you may refer to the official GDPR text or consult legal resources specializing in data protection.”

---

## ⚙️ Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/ahmadamira/AIXplain_project.git
cd AIXplain_project
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate   # On Linux/Mac
venv\Scripts\activate      # On Windows
```

### 3. Install Dependencies

```bash
pip install aixplain
pip install streamlit
pip install PyPDF2
pip install python-docx
```

### 4. Add API Keys

Add your aixplain API key and your Slack bot key.

### 5. Run the Frontend Application

```bash
streamlit run Frontend.py
```

---

## 📂 Datasets & Sources

* **Datasets**:

  * Kaggle Datasets.
* **Web Sources**:

  * [General Data Protection Regulation](https://gdpr-info.eu/)

---

## 🛠️ Tool Integration Steps

1. **aiXplain SDK**: Used to orchestrate the multi-agent workflow.
2. **Custom Python Tool**: Handles document parsing, chunking, and embedding generation.
3. **External APIs**:

   * **Federal Register API** → Tracks policy status.
4. **Vector Storage**: Embeddings stored for retrieval during RAG execution.

---

## 💬 Example Inputs & Outputs

### Example 1

**User**: *“How much did global RGDP grow in 2022 and please send a copy of the responses to the slack channel.”*
**Agent**: *“Global RGDP grew by 3.2% in 2022, a slowdown from 6% in 2021, reflecting weaker post-pandemic recovery and rising inflationary pressures.

Additionally, I have sent this information to the specified Slack channel as requested.”*

### Example 2

**User**: *“What are the International dimensions of data protection?”*
**Agent**: *“The international dimensions of data protection, as outlined by the European Commission, involve several key mechanisms to ensure that the personal data of EU citizens is protected even when it is transferred outside the EU. These mechanisms include:

Adequacy Decisions: The EU assesses whether a non-EU country provides an adequate level of data protection. If deemed sufficient, data can be transferred to that country without additional safeguards.

Standard Contractual Clauses (SCC): These are legal contracts that ensure that data protection standards are upheld when personal data is transferred to countries that do not have an adequacy decision.

Binding Corporate Rules (BCR): These are internal policies adopted by multinational companies to allow for the transfer of personal data within the organization while ensuring compliance with EU data protection standards.

These frameworks are essential for maintaining high data protection standards globally and ensuring the rights of individuals are respected regardless of where their data is processed.”*

---

## 🎥 Demo Video

👉   * [Project demo](https://drive.google.com/file/d/1dF2ZJePyYr1c2UF2JhS4kFd9lmPwEKQx/view?usp=sharing)

---

## 🔮 Future Improvements

* Add more specialized agents (summarization, analytics, compliance comparison).
* UI/UX enhancements.
* Support for multilingual regulations.
* Add caching/memory for faster repeated queries.
* Expanded tool ecosystem (Slack, Notion, Calendar integrations).

---

👨‍💻 **Maintainer**: [Ahmad Amira](https://github.com/ahmadamira)
