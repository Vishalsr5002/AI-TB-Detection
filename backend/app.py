import os
import numpy as np
import cv2
import tensorflow as tf
from flask import Flask, request, jsonify, render_template
from tensorflow.keras.models import load_model
from tensorflow.keras.layers import Conv2D
from flask_sqlalchemy import SQLAlchemy
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from flask_cors import CORS

app = Flask(__name__, template_folder="templates")
CORS(app)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tb_database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
class Patient(db.Model):

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100))
    age = db.Column(db.Integer)
    xray_probability = db.Column(db.Float)
    symptom_probability = db.Column(db.Float)
    final_probability = db.Column(db.Float)
    result = db.Column(db.String(100))
    pdf_report = db.Column(db.String(200))
    heatmap_image = db.Column(db.String(200))



MODEL_PATH = "models/xray_model.h5"
model = load_model(MODEL_PATH)

IMG_SIZE = 224


def preprocess_image(image_path):
    img = cv2.imread(image_path)
    img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
    img = img / 255.0
    img = np.reshape(img, (1, IMG_SIZE, IMG_SIZE, 3))
    return img


def find_last_conv_layer():
    for layer in reversed(model.layers):
        if isinstance(layer, Conv2D):
            return layer.name
    return None


def generate_gradcam(img_array):

    try:
        last_conv_layer = None
        for layer in reversed(model.layers):
            if isinstance(layer, tf.keras.layers.Conv2D):
                last_conv_layer = layer
                break

        if last_conv_layer is None:
            print("No Conv layer found.")
            return None

        grad_model = tf.keras.models.Model(
            [model.inputs],
            [last_conv_layer.output, model.output]
        )

        with tf.GradientTape() as tape:
            conv_outputs, predictions = grad_model(img_array)
            loss = predictions[:, 0]

        grads = tape.gradient(loss, conv_outputs)

        if grads is None:
            print("Gradients are None")
            return None

        pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
        conv_outputs = conv_outputs[0]

        heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
        heatmap = tf.squeeze(heatmap)

        heatmap = heatmap.numpy()

        if np.max(heatmap) == 0:
            print("Heatmap max is zero")
            return None

        heatmap = np.maximum(heatmap, 0)
        heatmap /= np.max(heatmap)

        return heatmap

    except Exception as e:
        print("GradCAM error:", e)
        return None


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():

    file = request.files["file"]
    symptoms = request.form.getlist("symptoms")
    name = request.form.get("name")
    age = request.form.get("age")

    upload_folder = "static/uploads"
    heatmap_folder = "static/heatmaps"
    report_folder = "static/reports"

    os.makedirs(upload_folder, exist_ok=True)
    os.makedirs(heatmap_folder, exist_ok=True)
    os.makedirs(report_folder, exist_ok=True)

    file_path = os.path.join(upload_folder, file.filename)
    file.save(file_path)

    processed_image = preprocess_image(file_path)

    prediction = model.predict(processed_image)[0][0]

    tb_probability = float(prediction)
    normal_probability = float(1 - prediction)

    total_symptoms = 7
    symptom_probability = len(symptoms) / total_symptoms

    final_tb_probability = (0.7 * tb_probability) + (0.3 * symptom_probability)

    result = "Tuberculosis Likely" if final_tb_probability > 0.5 else "Unlikely TB"

    heatmap = generate_gradcam(processed_image)
    heatmap_url = ""

    if heatmap is not None:

        heatmap = cv2.resize(heatmap, (IMG_SIZE, IMG_SIZE))
        heatmap = np.uint8(255 * heatmap)
        heatmap = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)

        original = cv2.imread(file_path)
        original = cv2.resize(original, (IMG_SIZE, IMG_SIZE))

        superimposed = cv2.addWeighted(original, 0.6, heatmap, 0.4, 0)

        heatmap_path = os.path.join(heatmap_folder, "gradcam.jpg")

        cv2.imwrite(heatmap_path, superimposed)

        heatmap_url = "/static/heatmaps/gradcam.jpg"

    report_path = os.path.join(report_folder, "TB_Report.pdf")

    doc = SimpleDocTemplate(report_path)

    styles = getSampleStyleSheet()

    elements = []
    elements.append(Paragraph("<b>Tuberculosis Detection Report</b>", styles["Title"]))
    elements.append(Spacer(1, 0.3 * inch))
    elements.append(Paragraph(f"Patient Name: {name}", styles["Normal"]))
    elements.append(Paragraph(f"Age: {age}", styles["Normal"]))
    elements.append(Spacer(1, 0.2 * inch))
    elements.append(Paragraph(f"X-ray TB Probability: {round(tb_probability*100,2)}%", styles["Normal"]))
    elements.append(Paragraph(f"Symptom Probability: {round(symptom_probability*100,2)}%", styles["Normal"]))
    elements.append(Paragraph(f"Final TB Probability: {round(final_tb_probability*100,2)}%", styles["Normal"]))
    elements.append(Spacer(1, 0.3 * inch))
    elements.append(Paragraph(f"Final Result: {result}", styles["Heading2"]))
    elements.append(Spacer(1, 0.3 * inch))

    if heatmap_url != "":

        elements.append(Paragraph("Grad-CAM Heatmap:", styles["Heading2"]))
        elements.append(Spacer(1, 0.2 * inch))
        elements.append(Image(os.path.join(heatmap_folder, "gradcam.jpg"),
                              width=4*inch, height=4*inch))

    doc.build(elements)
    new_patient = Patient(
        name=name,
        age=int(age),
        xray_probability=round(tb_probability*100,2),
        symptom_probability=round(symptom_probability*100,2),
        final_probability=round(final_tb_probability*100,2),
        result=result,
        pdf_report="/static/reports/TB_Report.pdf",
        heatmap_image=heatmap_url
    )

    db.session.add(new_patient)
    db.session.commit()

    return jsonify({
        "result": result,
        "xray_tb_probability": round(tb_probability * 100, 2),
        "normal_probability": round(normal_probability * 100, 2),
        "symptom_probability": round(symptom_probability * 100, 2),
        "final_tb_probability": round(final_tb_probability * 100, 2),
        "heatmap_url": heatmap_url,
        "report_url": "/static/reports/TB_Report.pdf"
    })


@app.route("/patients", methods=["GET"])
def get_patients():
    patients = Patient.query.all()
    data = []
    for p in patients:
        data.append({
            "id": p.id,
            "name": p.name,
            "age": p.age,
            "result": p.result,
            "report": p.pdf_report
        })
    return jsonify(data)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        from sqlalchemy import inspect, text

        inspector = inspect(db.engine)
        columns = [col["name"] for col in inspector.get_columns("patient")]
        if "xray_probability" not in columns:
            db.session.execute(text("ALTER TABLE patient ADD COLUMN xray_probability FLOAT"))
        if "symptom_probability" not in columns:
            db.session.execute(text("ALTER TABLE patient ADD COLUMN symptom_probability FLOAT"))
        if "final_probability" not in columns:
            db.session.execute(text("ALTER TABLE patient ADD COLUMN final_probability FLOAT"))

        db.session.commit()
    app.run(debug=True)
