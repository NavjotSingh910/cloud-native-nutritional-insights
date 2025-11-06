# backend/data_analysis.py
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import json, os, time

CSV = "All_Diets.csv"
OUT = "output"

def load_and_clean(path):
    df = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]
    needed = ['Diet_type', 'Protein(g)', 'Carbs(g)', 'Fat(g)']
    for c in needed:
        if c not in df.columns:
            raise ValueError(f"Missing column: {c}")
    for c in ['Protein(g)', 'Carbs(g)', 'Fat(g)']:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    df[['Protein(g)', 'Carbs(g)', 'Fat(g)']] = (
        df[['Protein(g)', 'Carbs(g)', 'Fat(g)']].fillna(df[['Protein(g)', 'Carbs(g)', 'Fat(g)']].mean())
    )
    df['Diet_type'] = df['Diet_type'].astype(str).str.strip().str.lower()
    if 'Cuisine' in df.columns:
        df['Cuisine'] = df['Cuisine'].astype(str).str.strip().str.lower()
    return df

def compute_metrics(df):
    df['Protein_to_Carbs_ratio'] = df['Protein(g)'] / (df['Carbs(g)'] + 1e-9)
    df['Carbs_to_Fat_ratio'] = df['Carbs(g)'] / (df['Fat(g)'] + 1e-9)

    avg_macros = df.groupby('Diet_type')[['Protein(g)','Carbs(g)','Fat(g)']].mean().reset_index()
    top5 = df.sort_values('Protein(g)', ascending=False).groupby('Diet_type').head(5)
    highest_mean = avg_macros.loc[avg_macros['Protein(g)'].idxmax()].to_dict()
    top_recipe = df.loc[df['Protein(g)'].idxmax()].to_dict()
    counts = df['Diet_type'].value_counts().reset_index()
    counts.columns = ['Diet_type', 'Recipe_count']

    cuisines = pd.DataFrame()
    if 'Cuisine' in df.columns:
        cuisines = df.groupby(['Diet_type','Cuisine']).size().reset_index(name='count')

    return dict(df=df, avg_macros=avg_macros, top5=top5,
                highest_mean=highest_mean, top_recipe=top_recipe,
                counts=counts, cuisines=cuisines)

def plot_bar(avg_macros, outdir):
    avg_m = avg_macros.melt(id_vars='Diet_type', var_name='Macro', value_name='Grams')
    plt.figure(figsize=(10,6))
    sns.barplot(data=avg_m, x='Diet_type', y='Grams', hue='Macro')
    plt.title('Average macronutrients by Diet Type')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(os.path.join(outdir,'avg_macros_bar.png'))
    plt.close()

def plot_scatter(df, outdir):
    plt.figure(figsize=(8,6))
    sns.scatterplot(data=df, x='Carbs(g)', y='Protein(g)', hue='Diet_type', alpha=0.7)
    plt.title('Protein vs Carbs by Diet Type')
    plt.tight_layout()
    plt.savefig(os.path.join(outdir,'protein_vs_carbs_scatter.png'))
    plt.close()

def plot_heatmap(df, outdir):
    corr = df[['Protein(g)','Carbs(g)','Fat(g)']].corr()
    plt.figure(figsize=(7,5))
    sns.heatmap(corr, annot=True, cmap='coolwarm', fmt='.2f')
    plt.title('Correlation Heatmap')
    plt.tight_layout()
    plt.savefig(os.path.join(outdir,'correlation_heatmap.png'))
    plt.close()

def plot_pie(counts, outdir):
    plt.figure(figsize=(6,6))
    plt.pie(counts['Recipe_count'], labels=counts['Diet_type'], autopct='%1.1f%%', startangle=140)
    plt.title('Recipe Distribution by Diet Type')
    plt.tight_layout()
    plt.savefig(os.path.join(outdir,'recipe_distribution_pie.png'))
    plt.close()

def export_results(m, outdir):
    os.makedirs(outdir, exist_ok=True)
    m['df'].to_csv(os.path.join(outdir,'processed_all_diets.csv'), index=False)
    m['avg_macros'].to_csv(os.path.join(outdir,'avg_macros_by_diet.csv'), index=False)
    m['top5'].to_csv(os.path.join(outdir,'top_protein_per_diet.csv'), index=False)
    m['counts'].to_csv(os.path.join(outdir,'recipe_counts_by_diet.csv'), index=False)
    summary = {
        "execution_time_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "avg_macros": m['avg_macros'].to_dict(orient='records'),
        "top5": m['top5'].to_dict(orient='records'),
        "highest_mean_protein_diet": m['highest_mean'],
        "top_single_recipe": m['top_recipe'],
        "recipe_counts": m['counts'].to_dict(orient='records')
    }
    if not m['cuisines'].empty:
        summary["cuisines"] = m['cuisines'].to_dict(orient='records')
    with open(os.path.join(outdir,'results_full.json'), 'w') as f:
        json.dump(summary, f, indent=2)

def main():
    start = time.time()
    df = load_and_clean(CSV)
    metrics = compute_metrics(df)
    export_results(metrics, OUT)
    plot_bar(metrics['avg_macros'], OUT)
    plot_scatter(metrics['df'], OUT)
    plot_heatmap(metrics['df'], OUT)
    plot_pie(metrics['counts'], OUT)
    print(f"✅ Done. Outputs in ./{OUT}  |  Time: {round(time.time()-start,2)}s")

if __name__ == "__main__":
    main()
