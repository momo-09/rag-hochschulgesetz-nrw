from pypdf import PdfReader

reader = PdfReader("data/hg_nrw.pdf")              
print("Seiten:", len(reader.pages))           
seite = reader.pages[14]            
print(seite.extract_text())