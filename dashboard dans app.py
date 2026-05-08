import json

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/login')

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM vente.fruit")
    fruits = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM vente.client")
    clients = cur.fetchone()[0]

    cur.execute("SELECT COALESCE(SUM(total),0) FROM vente.vente")
    ventes = cur.fetchone()[0]

    cur.execute("""
        SELECT nom, quantite_disponible
        FROM vente.vue_stock_alerte
    """)
    alertes = cur.fetchall()

    cur.execute("""
        SELECT f.nom, COALESCE(SUM(d.quantite),0)
        FROM vente.detail_vente d
        JOIN vente.fruit f ON d.id_fruit = f.id_fruit
        GROUP BY f.nom
    """)
    ventes_data = cur.fetchall()

    cur.execute("""
        SELECT f.nom, s.quantite_disponible
        FROM vente.stock s
        JOIN vente.fruit f ON s.id_fruit = f.id_fruit
    """)
    stock_data = cur.fetchall()

    cur.close()
    conn.close()

    fruits_labels = json.dumps([v[0] for v in ventes_data])
    fruits_values = json.dumps([int(v[1]) for v in ventes_data])

    stock_labels = json.dumps([s[0] for s in stock_data])
    stock_values = json.dumps([int(s[1]) for s in stock_data])

    return render_template(
        'dashboard.html',
        fruits=fruits,
        clients=clients,
        ventes=ventes,
        alertes=alertes,
        fruits_labels=fruits_labels,
        fruits_values=fruits_values,
        stock_labels=stock_labels,
        stock_values=stock_values
    )