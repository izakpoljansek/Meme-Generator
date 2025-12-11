from flask import Flask, render_template, request, send_file
import os
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "uploads"
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        file = request.files.get("image")
        top_text = request.form.get("top_text", "")
        bottom_text = request.form.get("bottom_text", "")

        if not file:
            return "Naloži sliko!", 400

        image_path = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
        file.save(image_path)

        img = Image.open(image_path).convert("RGB")
        draw = ImageDraw.Draw(img)
        width, height = img.size

        # >>> FONT ZA MEME <<<
        font_size = int(height / 15)        # večja številka = večji font
        try:
            # če imaš Impact.ttf ali kaj podobnega v projektu, daj sem ime datoteke
            font = ImageFont.truetype("Impact.ttf", font_size)
        except OSError:
            try:
                font = ImageFont.truetype("DejaVuSans-Bold.ttf", font_size)
            except OSError:
                font = ImageFont.load_default()

        def draw_centered(text, y):
            if not text:
                return
            text = text.upper()

            # izmeri velikost teksta
            bbox = draw.textbbox((0, 0), text, font=font)
            text_w = bbox[2] - bbox[0]
            text_h = bbox[3] - bbox[1]
            x = width / 2

            # bela črka + črn rob (klasičen meme stil)
            draw.text(
                (x, y),
                text,
                font=font,
                fill="white",
                stroke_width=max(2, font_size // 15),
                stroke_fill="black",
                anchor="ms"  # middle, center
            )

        # malo od roba stran
        top_y = int(height * 0.22)
        bottom_y = int(height * 0.92)

        if top_text:
            draw_centered(top_text, top_y)
        if bottom_text:
            draw_centered(bottom_text, bottom_y)

        img_io = BytesIO()
        img.save(img_io, "JPEG", quality=95)
        img_io.seek(0)
        return send_file(img_io, mimetype="image/jpeg")

    return render_template("index.html")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
