from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from database import get_db_connection
from scraper import scrape_esu_news
from data_processing import clean_province
import pandas as pd
import os

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "uac_secret_key_for_strategic_intelligence")

@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn, db_type = get_db_connection()
        cursor = conn.cursor()
        query = "SELECT * FROM decanatlogin WHERE username = ? AND password = ?"
        cursor.execute(query, (username, password))
        user = cursor.fetchone()
        conn.close()
        if user:
            session['username'] = username
            session['role'] = user['role'] if db_type == "sqlite" else user[3]
            return redirect(url_for('dashboard'))
        else:
            error = 'Identifiants invalides.'
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'username' not in session: return redirect(url_for('login'))
    
    news = scrape_esu_news()[:5]
    conn, db_type = get_db_connection()
    
    # Sex distribution
    df_sexe = pd.read_sql_query("SELECT Sexe, COUNT(*) as total FROM etudiant GROUP BY Sexe", conn)
    
    # Decisions distribution
    df_perf = pd.read_sql_query("SELECT decision, COUNT(*) as total FROM inscription WHERE decision != '' GROUP BY decision", conn)
    
    # Standardized Provinces for Dashboard
    df_etudiants = pd.read_sql_query("SELECT ProvinceOrigine FROM etudiant", conn)
    df_etudiants['ProvinceStandard'] = df_etudiants['ProvinceOrigine'].apply(clean_province)
    df_prov = df_etudiants['ProvinceStandard'].value_counts().reset_index()
    df_prov.columns = ['Province', 'total']
    
    # Inscriptions by Filiere (CodPro)
    df_insc = pd.read_sql_query("SELECT CodPro, COUNT(*) as total FROM inscription GROUP BY CodPro", conn)
    
    conn.close()
    
    return render_template('dashboard.html',
                           username=session['username'],
                           external_news=news,
                           sexe_labels=df_sexe['Sexe'].tolist(), sexe_data=df_sexe['total'].tolist(),
                           prov_labels=df_prov['Province'].tolist(), prov_data=df_prov['total'].tolist(),
                           insc_labels=df_insc['CodPro'].tolist(), insc_data=df_insc['total'].tolist(),
                           perf_labels=df_perf['decisanl'].tolist(), perf_data=df_perf['total'].tolist())

@app.route('/analyse-interne')
def analyse_interne():
    if 'username' not in session: return redirect(url_for('login'))
    
    conn, db_type = get_db_connection()
    
    # 1. Insolvency Risk per Promotion
    df_money = pd.read_sql_query("""

SELECT 
    pr.CodPro,
    SUM(COALESCE(p.total_paid, 0)) AS paid,
    SUM(COALESCE(f.total_fees, 0)) AS total

FROM inscription i

LEFT JOIN (
    SELECT idinscription, SUM(montantpaye) AS total_paid
    FROM payefraisacademique
    WHERE statut = 1
    GROUP BY idinscription
) p ON i.idinscription = p.idinscription

LEFT JOIN (
    SELECT CodPro, anneeacad, SUM(Montant) AS total_fees
    FROM fraisacademiques
    GROUP BY CodPro, anneeacad
) f ON i.CodPro = f.CodPro 
     AND i.AnneeAcad = f.anneeacad

LEFT JOIN promotion pr ON i.CodPro = pr.CodPro

WHERE i.suppression = 0

GROUP BY pr.CodPro

""", conn)

    # Avoid division by zero
    df_money['insolvency_rate'] = df_money.apply(
        lambda row: (1 - row['paid'] / row['total']) * 100 if row['total'] > 0 else 0, axis=1
    )
    
    # 2. Failure Rate per Filiere
    # Assuming 'AJ' means failure or using a threshold if we had marks
    df_results = pd.read_sql_query("SELECT CodPro, decision FROM inscription", conn)
    df_results['is_failure'] = df_results['decision'].apply(lambda x: 1 if x == 'AJ' else 0)
    df_fail = df_results.groupby('CodPro')['is_failure'].mean().reset_index()
    df_fail['failure_rate'] = df_fail['is_failure'] * 100
    
    # 3. Geo distribution (standardized)
    df_etud = pd.read_sql_query("SELECT ProvinceOrigine FROM etudiant", conn)
    df_etud['ProvinceStandard'] = df_etud['ProvinceOrigine'].apply(clean_province)
    df_geo = df_etud['ProvinceStandard'].value_counts().reset_index()
    df_geo.columns = ['Province', 'total']
    
    conn.close()
    
    return render_template('analyse_interne.html',
                           insolvency_labels=df_money['CodPro'].tolist(),
                           insolvency_data=df_money['insolvency_rate'].tolist(),
                           failure_labels=df_fail['CodPro'].tolist(),
                           failure_data=df_fail['failure_rate'].tolist(),
                           geo_labels=df_geo['Province'].tolist(),
                           geo_data=df_geo['total'].tolist())

@app.route('/veille-externe')
def veille_externe():
    if 'username' not in session: return redirect(url_for('login'))
    news = scrape_esu_news()
    return render_template('veille_externe.html', external_news=news)

@app.route('/parametres')
def parametres():
    if 'username' not in session: return redirect(url_for('login'))
    return render_template('parametres.html')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
