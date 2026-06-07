from fastapi import APIRouter, Response, status, Request
import xml.etree.ElementTree as ET
from app.state import app_state

router = APIRouter()

@router.post("/soap", status_code=status.HTTP_200_OK)
async def soap_endpoint(request: Request):
    raw_body = await request.body()
    body_str = raw_body.decode("utf-8")

    try:
        root = ET.fromstring(body_str)
        
        namespaces = {
            "soapenv": "http://schemas.xmlsoap.org/soap/envelope/",
            "web": "http://www.examples.com/wsdl/TrackingService.wsdl"
        }
        
        driver_id_node = root.find(".//driverId", namespaces)
        if driver_id_node is None or not driver_id_node.text:
            return Response(content="<Error>Missing driverId</Error>", status_code=400, media_type="text/xml")
            
        driver_id = driver_id_node.text.strip()

    except ET.ParseError as e:
        print(f"❌ [SOAP Python] Erreur de parsing XML : {e}")
        return Response(content="<Error>Malformed XML</Error>", status_code=400, media_type="text/xml")

    driver_exists = driver_id in app_state.drivers
    status_text = "ACTIVE" if driver_exists else "NOT_FOUND"

    soap_response_xml = f"""<?xml version="1.0" encoding="utf-8"?>
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:web="http://www.examples.com/wsdl/TrackingService.wsdl">
   <soapenv:Body>
      <web:GetDriverStatusResponse>
         <web:status>{status_text}</web:status>
      </web:GetDriverStatusResponse>
   </soapenv:Body>
</soapenv:Envelope>"""

    return Response(
        content=soap_response_xml,
        status_code=status.HTTP_200_OK,
        media_type="text/xml"
    )