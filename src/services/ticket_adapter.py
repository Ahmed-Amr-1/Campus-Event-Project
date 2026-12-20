from io import BytesIO
from PIL import Image, ImageOps
import qrcode
import zxingcpp


def read_image(upload):
    if not upload or not upload.filename:
        raise ValueError("Choose a PNG or JPEG")
    try:
        image = Image.open(BytesIO(upload.read(5*1024*1024+1)),formats=["PNG","JPEG"])
        if image.width*image.height > 16000000:
            raise ValueError("Image too large")
        return ImageOps.exif_transpose(image).convert("RGB")
    except (OSError,Image.DecompressionBombError, SyntaxError) as error:
        raise ValueError("Unreadable picture") from error


def png(image):
    result = BytesIO()
    image.save(result,format="PNG")
    return result.getvalue()


def club_logo(upload):
    image = read_image(upload)
    image.thumbnail((320,320))
    return png(image)


class TicketAdapter:
    def make(self, code):
        return png(qrcode.make(code))

    def scan(self, upload):
        image = read_image(upload)
        result = zxingcpp.read_barcode(image,formats=zxingcpp.BarcodeFormat.QRCode)
        if not result or len(result.text)!=48 or any(c not in "0123456789abcdef" for c in result.text):
            raise ValueError("Invalid QR ticket")
        return result.text
