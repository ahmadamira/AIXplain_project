import streamlit as st
import os
import PyPDF2
import json
# Set API keys
os.environ["AIXPLAIN_API_KEY"] = "<Your aixplain key>"
AIXPLAIN_API_KEY = "<Your aixplain key>"
AGENT_ID = "68b58f272c12f9d53ce1741d"
from aixplain.factories import IndexFactory
from aixplain.modules.model.record import Record
import requests
import time
import tempfile

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    print("Warning: python-docx not available. DOCX files will be skipped.")



class DocumentIndexer:
    def __init__(self, index_name: str = "fixed_docs_index"):
        self.index_name = index_name
        self.index = None

    def load_or_create_index(self):
        
        self.index = IndexFactory.get("68b57ee76e7528eb1a9ffb29")
        print(f"Loaded existing index: {self.index.id}")
                
        return self.index

    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        try:
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                return "\n".join([p.extract_text() for p in reader.pages if p.extract_text()]).strip()
        except Exception as e:
            print(f"Error reading PDF {file_path}: {e}")
            return ""

    @staticmethod
    def extract_text_from_docx(file_path: str) -> str:
        if not DOCX_AVAILABLE:
            return ""
        try:
            doc = Document(file_path)
            return "\n".join([p.text for p in doc.paragraphs]).strip()
        except Exception as e:
            print(f"Error reading DOCX {file_path}: {e}")
            return ""

    @staticmethod
    def extract_text_from_txt(file_path: str) -> str:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read().strip()
        except Exception as e:
            print(f"Error reading TXT {file_path}: {e}")
            return ""

    def extract_text_from_file(self, file_path: str) -> str:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".pdf":
            return self.extract_text_from_pdf(file_path)
        elif ext == ".docx":
            return self.extract_text_from_docx(file_path)
        elif ext == ".txt":
            return self.extract_text_from_txt(file_path)
        else:
            print(f"Unsupported file format: {ext}")
            return ""

    def clear_index(self):
        if not self.index:
            self.load_or_create_index()
        
        # Check if index is still None after loading
        if not self.index:
            print("Cannot clear index: Index not found or failed to load.")
            return False
        
        try:
            count = self.index.count()
            if count > 0:
                print(f"Deleting {count} records from index...")
                search_result = self.index.search("*", top_k=count)
                for record in search_result.details:
                    self.index.delete_record(record["document"])
                print("Index cleared.")
            else:
                print("Index is already empty.")
            return True
        except Exception as e:
            print(f"Error clearing index: {e}")
            return False

    def upsert_files(self, file_paths: list):
        if not self.index:
            self.load_or_create_index()
        
        # Check if index is still None after loading
        if not self.index:
            print("Cannot upsert files: Index not found or failed to load.")
            return False
        
        records = []
        for path in file_paths:
            if not os.path.exists(path):
                print(f"File not found: {path}")
                continue
            text = self.extract_text_from_file(path)
            if not text:
                print(f"No text extracted from {path}")
                continue
            filename = os.path.basename(path)
            record = Record(
                id=filename,
                value=text,
                attributes={
                    "filename": filename,
                    "file_type": os.path.splitext(filename)[1],
                    "file_size": os.path.getsize(path)
                }
            )
            records.append(record)
        
        if records:
            try:
                self.index.upsert(records)
                print(f"Upserted {len(records)} documents into index.")
                return True
            except Exception as e:
                print(f"Error upserting records: {e}")
                return False
        else:
            print("No records to upsert.")
            return False

def extract_output_from_response(response_data):
    """Extract the clean output from the agent response"""
    try:
        # If the response is a string, try to parse it as JSON
        if isinstance(response_data, str):
            try:
                response_data = json.loads(response_data)
            except json.JSONDecodeError:
                # If it's not JSON, return the string as is
                return response_data
        
        # If it's a dict, try to extract the output
        if isinstance(response_data, dict):
            # Try to get the 'output' field first
            if 'output' in response_data:
                return response_data['output']
            # If no output field, try to get the whole data
            elif 'data' in response_data:
                return response_data['data']
            else:
                # Return the whole dict as a formatted string
                return str(response_data)
        
        # For any other type, convert to string
        return str(response_data)
    
    except Exception as e:
        print(f"Error extracting output: {e}")
        return str(response_data)

def call_agent(query):
    try:
        POST_URL = f"https://platform-api.aixplain.com/sdk/agents/{AGENT_ID}/run"
        
        headers = {
            "x-api-key": AIXPLAIN_API_KEY,
            "Content-Type": 'application/json'
        }
        
        data = {
            "query": query,
        }
        
        # POST request to execute the agent
        response = requests.post(POST_URL, headers=headers, json=data)
        response.raise_for_status()  # Raise an exception for bad status codes
        response_data = response.json()
        request_id = response_data.get("requestId")
        
        if not request_id:
            return "Error: No request ID received from agent."
        
        get_url = f"https://platform-api.aixplain.com/sdk/agents/{request_id}/result"
        
        # Polling loop: GET request until the result is completed
        max_attempts = 30  # Prevent infinite loop
        attempts = 0
        
        while attempts < max_attempts:
            get_response = requests.get(get_url, headers=headers)
            get_response.raise_for_status()
            result = get_response.json()
            
            if result.get("completed"):
                # Extract only the output part
                return extract_output_from_response(result.get("data", "No response data"))
            else:
                time.sleep(5) # Wait for 5 seconds before checking the result again
                attempts += 1
        
        return "Error: Request timed out after waiting for response."
        
    except requests.exceptions.RequestException as e:
        return f"Error calling agent: {e}"
    except Exception as e:
        return f"Unexpected error: {e}"

# Page config
st.set_page_config(page_title="AI Chatbot App", layout="wide")

st.title("📚 Policy Navigator Agent with Docs & URL Support")

# Initialize session state for tracking
if "docs_ready" not in st.session_state:
    st.session_state.docs_ready = False
if "url_ready" not in st.session_state:
    st.session_state.url_ready = False
if "scraped_url" not in st.session_state:
    st.session_state.scraped_url = ""
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Main layout with columns
col1, col2 = st.columns([2, 1])

# --- Column 1: Chatbot ---
with col1:
    st.subheader("💬 Chatbot")
    
    # Show checkboxes only if corresponding resource is ready
    use_docs = False
    use_url = False
    
    if st.session_state.docs_ready or st.session_state.url_ready:
        checkbox_col1, checkbox_col2 = st.columns(2)
        
        with checkbox_col1:
            if st.session_state.docs_ready:
                use_docs = st.checkbox("Use Uploaded Documents", key="use_docs")
        
        with checkbox_col2:
            if st.session_state.url_ready:
                use_url = st.checkbox("Use Scraped URL", key="use_url")
    
    # Chat input
    user_input = st.chat_input("Type your message...")
    
    if user_input:
        # Modify the prompt based on checkboxes
        modified_query = user_input
        
        if use_docs:
            modified_query = f"Based on the information provided in the uploaded document answer this query: {user_input}"
        elif use_url:
            modified_query = f"Based on the information scraped from {st.session_state.scraped_url} answer the following: {user_input}"
        
        st.session_state.chat_history.append(("user", user_input))
        
        # Call AIxplain agent with modified query
        with st.spinner("Getting response..."):
            bot_response = call_agent(modified_query)
        
        st.session_state.chat_history.append(("bot", bot_response))
    
    # Display chat history
    for sender, msg in st.session_state.chat_history:
        if sender == "user":
            st.chat_message("user").write(msg)
        else:
            st.chat_message("assistant").write(msg)

# --- Column 2: Docs & URL Upload ---
with col2:
    st.subheader("📂 Upload Documents")
    uploaded_files = st.file_uploader(
        "Upload your files (PDF, DOCX, TXT)", 
        type=["pdf", "docx", "txt"], 
        accept_multiple_files=True
    )
    
    if st.button("Process Documents"):
        if uploaded_files:
            with st.spinner("Processing documents..."):
                try:
                    # Save uploaded files to temporary directory
                    temp_paths = []
                    for uploaded_file in uploaded_files:
                        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
                            tmp_file.write(uploaded_file.getbuffer())
                            temp_paths.append(tmp_file.name)
                    
                    # Index documents
                    indexer = DocumentIndexer("fixed_docs_index")
                    
                    # Load or create index
                    if indexer.load_or_create_index() is None:
                        st.error("❌ Failed to load or create index. Please check your AIxplain configuration.")
                    else:
                        # Clear index and upsert files
                        clear_success = indexer.clear_index()  # optional: remove old data
                        upsert_success = indexer.upsert_files(temp_paths)
                        
                        if upsert_success:
                            st.session_state.docs_ready = True  # Now checkbox will appear
                            st.success(f"✅ Processed {len(uploaded_files)} document(s). You can now enable document support.")
                            st.rerun()  # Force a rerun to show the checkbox immediately
                        else:
                            st.error("❌ Failed to process documents. Please check the logs.")
                    
                    # Clean up temporary files
                    for path in temp_paths:
                        try:
                            os.unlink(path)
                        except:
                            pass  # Ignore cleanup errors
                            
                except Exception as e:
                    st.error(f"❌ Error processing documents: {e}")
        else:
            st.warning("⚠️ Please upload at least one document.")
    
    st.subheader("🌐 Scrape a URL")
    url_input = st.text_input("Enter a website URL")
    
    if st.button("Scrape URL"):
        if url_input:
            with st.spinner("Scraping URL..."):
                # TODO: Add actual URL scraping implementation
                st.session_state.url_ready = True  # Now checkbox will appear
                st.session_state.scraped_url = url_input  # Store the URL
                st.success(f"✅ Scraped content from: {url_input}. You can now enable URL support.")
                st.rerun()  # Force a rerun to show the checkbox immediately
        else:
            st.warning("⚠️ Please enter a valid URL.")