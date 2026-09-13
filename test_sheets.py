from app.models.lead import Lead
from app.services.sheets import append_row, read_all

lead = Lead(
    uuid="uuid-test-1",
    name="Test Company",
    address="Test Address",
    phone="9999999999",
    website="https://example.com",
    email="test@example.com",
    lat=52.5200,
    lon=13.4050,
    query="test company",
)

append_row(lead.to_row())

data = read_all()
print("Rows in sheet:")
print(data)

