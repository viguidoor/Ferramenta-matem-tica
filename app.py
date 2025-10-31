from flask import Flask, render_template_string, request
import statistics as st

app = Flask(__name__)

# ======= Função manual de quartil =======
def quartil_manual(valores, q):
    n = len(valores)
    pos = (n + 1) * q / 4
    if pos.is_integer():
        return valores[int(pos) - 1]
    else:
        i = int(pos)
        frac = pos - i
        return valores[i - 1] + (valores[i] - valores[i - 1]) * frac

# ======= HTML =======
HTML = """
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <title>Atividade de Estatística</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f0f0f0;
            padding: 30px;
        }
        h2 {
            text-align: center;
            color: #333;
        }
        form {
            background: white;
            padding: 20px;
            border-radius: 10px;
            width: 420px;
            margin: 0 auto;
            box-shadow: 0 0 10px rgba(0,0,0,0.1);
        }
        input {
            width: 100%;
            margin: 6px 0;
            padding: 8px;
            border: 1px solid #ccc;
            border-radius: 5px;
        }
        button {
            background: #007bff;
            color: white;
            border: none;
            padding: 10px;
            width: 100%;
            border-radius: 5px;
            cursor: pointer;
        }
        button:hover {
            background: #0056b3;
        }
        .result {
            margin-top: 20px;
            background: #fff;
            padding: 15px;
            border-radius: 10px;
        }
        .correto { color: green; font-weight: bold; }
        .errado { color: red; font-weight: bold; }
    </style>
</head>
<body>
    <h2>Atividade de Estatística</h2>
    <form method="post">
        <h4>Digite os 5 valores iniciais:</h4>
        {% for i in range(5) %}
        <input type="number" step="any" name="val{{i}}" required placeholder="Valor {{i+1}}">
        {% endfor %}

        <h4>Respostas do aluno:</h4>
        <input type="number" step="any" name="media" placeholder="Média" required>
        <input type="number" step="any" name="moda" placeholder="Moda" required>
        <input type="number" step="any" name="mediana" placeholder="Mediana" required>
        <input type="number" step="any" name="q1" placeholder="1° Quartil" required>
        <input type="number" step="any" name="q2" placeholder="2° Quartil" required>
        <input type="number" step="any" name="q3" placeholder="3° Quartil" required>
        <button type="submit">Verificar</button>
    </form>

    {% if resultado %}
    <div class="result">
        <h4>Resultados:</h4>
        {{ resultado|safe }}
    </div>
    {% endif %}
</body>
</html>
"""

# ======= APP =======
@app.route("/", methods=["GET", "POST"])
def index():
    resultado = ""
    if request.method == "POST":
        try:
            valores = [float(request.form[f"val{i}"]) for i in range(5)]
            valores.sort()

            # Cálculos
            media = round(sum(valores)/len(valores), 2)
            try:
                moda = st.mode(valores)
            except st.StatisticsError:
                moda = "Inexistente"
            mediana = round(st.median(valores), 2)
            q1 = round(quartil_manual(valores, 1), 2)
            q2 = round(quartil_manual(valores, 2), 2)
            q3 = round(quartil_manual(valores, 3), 2)

            respostas = {
                "Média": (float(request.form["media"]), media),
                "Moda": (request.form["moda"], moda),
                "Mediana": (float(request.form["mediana"]), mediana),
                "1° Quartil": (float(request.form["q1"]), q1),
                "2° Quartil": (float(request.form["q2"]), q2),
                "3° Quartil": (float(request.form["q3"]), q3),
            }

            resultado = "<ul>"
            for nome, (resp, correto) in respostas.items():
                if isinstance(correto, str):  # caso seja 'Inexistente'
                    certo = (resp.lower() == correto.lower())
                else:
                    try:
                        resp = float(resp)
                        certo = abs(resp - correto) < 0.01
                    except ValueError:
                        certo = False
                cor = "correto" if certo else "errado"
                emoji = "✔️" if certo else "❌"
                resultado += f"<li><b>{nome}:</b> Sua resposta = {resp}, Correta = {correto} → <span class='{cor}'>{emoji} {'Correta' if certo else 'Errada'}</span></li>"
            resultado += "</ul>"

        except Exception as e:
            resultado = f"<p style='color:red;'>Erro: {e}</p>"

    return render_template_string(HTML, resultado=resultado)

if __name__ == "__main__":
    app.run(debug=True)
