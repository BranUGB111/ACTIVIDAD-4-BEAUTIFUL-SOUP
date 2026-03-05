from __future__ import annotations

import time
from dataclasses import dataclass
from typing import List

import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


# Credenciales demo (saucedemo)
USER = "standard_user"
PASSWORD = "secret_sauce"
URL = "https://www.saucedemo.com/"


@dataclass
class Producto:
    nombre: str
    precio: str
    descripcion: str


def crear_driver(headless: bool = False) -> webdriver.Chrome:
    service = Service(ChromeDriverManager().install())
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1920,1080")
    if headless:
        options.add_argument("--headless=new")
    return webdriver.Chrome(service=service, options=options)


def login(driver: webdriver.Chrome, user: str, password: str) -> None:
    driver.get(URL)

    wait = WebDriverWait(driver, 15)

    wait.until(EC.presence_of_element_located((By.ID, "user-name"))).send_keys(user)
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.ID, "login-button").click()

    # Espera a que cargue la pantalla de inventario
    wait.until(EC.presence_of_element_located((By.ID, "inventory_container")))


def extraer_productos_con_bs4(driver: webdriver.Chrome) -> List[Producto]:
    html = driver.page_source
    soup = BeautifulSoup(html, "html.parser")

    items = soup.select("div.inventory_item")
    productos: List[Producto] = []

    for item in items:
        nombre = item.select_one(".inventory_item_name")
        precio = item.select_one(".inventory_item_price")
        desc = item.select_one(".inventory_item_desc")

        # defensivo (por si algún nodo no aparece)
        productos.append(
            Producto(
                nombre=nombre.get_text(strip=True) if nombre else "",
                precio=precio.get_text(strip=True) if precio else "",
                descripcion=desc.get_text(strip=True) if desc else "",
            )
        )

    return productos


def productos_a_dataframe(productos: List[Producto]) -> pd.DataFrame:
    df = pd.DataFrame([p.__dict__ for p in productos])
    # Normaliza/ordena columnas
    return df[["nombre", "precio", "descripcion"]]


def main() -> None:
    driver = crear_driver(headless=False)  # cámbialo a True si no quieres ver el navegador
    try:
        login(driver, USER, PASSWORD)

        productos = extraer_productos_con_bs4(driver)
        df = productos_a_dataframe(productos)

        print("\nDATAFRAME (primeras filas):")
        print(df.head())

        # Export opcional
        df.to_csv("productos_saucedemo.csv", index=False, encoding="utf-8")
        print("\nArchivo generado: productos_saucedemo.csv")

    finally:
        input("Presiona ENTER para cerrar el navegador...")
        driver.quit()


if __name__ == "__main__":
    main()