import pandas as pd
import matplotlib.pyplot as plt
from data import EXPORTS_DATA


def main():
    df = pd.DataFrame(EXPORTS_DATA)

    for wine_type in ["Tinto", "Blanco"]:
        df_type = df[df["wine_type"] == wine_type]

        by_country = df_type.groupby("country")["value_usd"].sum().sort_values(ascending=False)

        fig, ax = plt.subplots(figsize=(10, 8))
        ax.pie(
            by_country.values,
            labels=by_country.index,
            autopct='%1.1f%%',
            startangle=90,
        )
        ax.set_title(f"Exportaciones de Vino {wine_type} por País (USD)")
        plt.tight_layout()
        plt.savefig(f"pie_{wine_type.lower()}.png", dpi=150)
        print(f"Guardado: pie_{wine_type.lower()}.png")

        print(f"\n{wine_type}:")
        for country, value in by_country.items():
            print(f"  {country}: ${value:,.0f}")


if __name__ == "__main__":
    main()