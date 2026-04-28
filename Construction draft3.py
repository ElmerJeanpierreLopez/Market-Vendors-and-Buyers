# -*- coding: utf-8 -*-
"""
Created on Sun Apr 26 10:59:59 2026

@author: HP
"""

# Modelo de agentes - market

import random
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from collections import Counter

#############################################################################
# CLASES

class Buyer:
    def __init__(self, ID=0, types = ["mean","cheapest","last"]):
        self.ID = ID  # Variable para diferenciar cada instancia
        self.money = 2000
        self.product = 0
        self.ref_price = -5  # El comprador ajustará el precio de referencia en la primera compra
        self.memory = []     # Variable creada para mantener los precios en la mente del comprador 
        self.q = random.choice(range(2,7)) #Cantidad de registros en memoria
        self.visits = random.choice(range(1,4))
        self.cheap_ID = -1
        self.type = random.choice(types) # Comportamiento
        
        self.prices = [self.ref_price]
        

    def adjust_iternal_price(self,new_price, ID=0):
        if self.memory == []:   
            self.memory.append(new_price)  # Guardamos el primer precio como referencia
            self.ref_price = new_price
            self.cheap_ID = ID
        else:
            self.memory.append(new_price)

        recent_memory = np.array(self.memory[-self.q:]) # La memoria reciente consta de últimos registros según self.q
        if self.type == "mean":
            self.ref_price = recent_memory.mean() #Tomará el promedio.
        elif self.type == "cheapest":
            self.ref_price = recent_memory.min() #Tomará como referencia el menor.
        elif self.type == "last":
            self.ref_price = recent_memory[-1] # Toma como referencia el último precio.
        
        self.ref_price = round(self.ref_price,2)
    
    def update_reports(self):
        self.prices.append(self.ref_price)
        
        
class Seller:
    def __init__(self,ID=0, types=["cost_based","greedy","competence"]):
        self.ID = ID  # Variable para diferenciar cada instancia
        self.money = 100
        self.stock = 125
        self.price = random.choice(range(7,15)) # Generamos variación inicial entre los precios de los vendedores
        self.var = random.choice([0.05, 0.1, 0.2 ,0.3]) # Variación porcentual de precio
        self.type = random.choice(["cost_based","greedy","competence"]) # Comportamiento
        self.q = random.choice(range(2,7))
        self.sells = [0] # Servirá para almacenar el número de ventas diarias
        self.cost = 5
        self.profit = 0
        
        self.prices = [self.price]

    def adjust_internal_price(self, sample=None):
        if self.stock == 0:
            pass  # Si ya no hay stock queda el último precio
        else:
            
            avg_sales = np.mean(self.sells[-self.q:]) if len(self.sells) >= self.q else 4
            day_sales = self.sells[-1]
            
            if self.type == "cost_based":
                pass # Dado que el costo no cambia, el precio de venta no cambia.
                
            elif self.type == "greedy":
                
                if day_sales > 1.5 * avg_sales:
                    self.price *= (1 + self.var)  # Si vende mucho trata de subir el precio
                elif day_sales < 0.5 * avg_sales or avg_sales==0:
                    self.price *= (1 - self.var) # Si vende muy poco baja el precio.
                    self.price = max(self.price, self.cost)
    
            elif self.type == "competence":
    
                if day_sales > 1.5 * avg_sales:
                    self.price *= (1 + self.var)  # Si vende mucho trata de subir el precio
                elif day_sales < 0.5 * avg_sales or avg_sales==0:
                    if sample == []:
                        pass
                    else:
                        cheapest = min(sample, key=lambda v: v.price)
                        self.price = cheapest.price # Si vende muy poco baja el precio.
        
        self.price = round(self.price,2)
    
    def update_reports(self):
        if self.stock == 0:
            pass # Si ya se acabo el stock dejamos de registrar
        else:
            self.prices.append(self.price) # Guardamos los registros de precio
        self.sells.append(0) #Creamos nueva referencia de productos vendidos en el día
            
class Transaction:
    def __init__(self,buyer,seller):
        self.buyer = buyer
        self.seller = seller
        self.match = False  # Variable para control, permitirá saber si es que se trato de comprar o solo se estaba preguntando
        self.evaluation = None # Variable para guardar el resultado de la transacción

    def determining_sale(self):
        if self.seller.stock == 0: # NO STOCK - NO SALE
            return False
        
        if self.buyer.money <= 0: # NO MONEY - NO SALE
            print(f"Comprador {self.buyer.ID}: Sin dinero T_T")
            return False
        
        if self.seller.price <= self.buyer.ref_price: #ADEQUATE PRICE -- SALE!
            return True
        else:
            return False
            
    def asking_price(self):
        if self.seller.stock >= 0:  # Comprobamos que haya stock antes de dar precio
            self.buyer.ref_price = self.seller.price

    def sale(self):
        self.match = True
        self.evaluation = self.determining_sale()
        if self.evaluation:
            # BUYER
            self.buyer.product += 1
            self.buyer.money -= self.seller.price
            self.buyer.cheap_ID = self.seller.ID

            # SELLER
            self.seller.stock -= 1
            self.seller.money += self.seller.price
            self.seller.profit += (self.seller.price - self.seller.cost)


class Simulation:
    def __init__(self,n_buyers=30,n_vendors=8,days=25, b_type =["mean","cheapest","last"],
                 v_type=["cost_based","greedy","competence"]):
        self.n_buyers = n_buyers
        self.n_vendors = n_vendors
        self.days = days
        self.b_type = b_type
        self.v_type = v_type
    
    
    def process(self):
        
        report = {"price":[],
                  "purchases":[],
                  "profits":[],
                  "vendor_dead":[0]}
        
        self.buyers = [Buyer(i, self.b_type) for i in range(self.n_buyers)]
        self.vendors = [Seller(i, self.v_type) for i in range(self.n_vendors)]
        
        for day in range(self.days):
            prices = []
            purchases = 0
            
            for buyer in self.buyers:
                
                sample = [v for v in self.vendors if v.stock > 0] #El vendedor debe tener stock
                sample = random.sample(sample, min(buyer.visits, len(sample)))
                
                if self.vendors[buyer.cheap_ID] in sample and buyer.cheap_ID != -1:
                    pass
                else:
                    sample.append(self.vendors[buyer.cheap_ID])
                
                for vendor in sample:
                    Transaction(buyer, vendor).asking_price()
                
                vendor_choose = min(sample,key=lambda v: v.price)
                operation = Transaction(buyer, vendor_choose)
                operation.sale()
                
                if operation.evaluation :
                    prices.append(vendor_choose.price)
                    purchases += 1
                
                buyer.update_reports()
            
            # Promedio / si no hay ventas se colocará 0
            if prices == []:
                price_day = 0
            else:
                price_day = np.mean(np.array(prices))
            
            # Actualización de precios
            for vendor in self.vendors:
                others = [v for v in self.vendors if v.ID != vendor.ID and v.stock != 0]
                sample = random.sample(others, min(2, len(others)))
                vendor.adjust_internal_price(sample)
                
                vendor.update_reports()
                
                if vendor.stock == 0:
                    report["vendor_dead"][-1] += 1
            
            
            report["vendor_dead"].append(0)
            report["price"].append(price_day)    
            report["purchases"].append(purchases)

        
        
        self.report = report
        
        # DESCRIPCIÓN DE LOS ELEMENTOS DE SIMULACION
        tmp = []
        for element in self.buyers + self.vendors:
            tmp.append(element.type)
        
        self.counts = Counter(tmp)
        
    def description(self, verbose=True):
        
        counts = self.counts
        
        if verbose:
            print("Simulación")
            print(f"Compradores: {self.n_buyers} - Vendedores: {self.n_vendors}")
            print(f"COMPRADORES Mean: {counts['mean']} - Cheapest: {counts['cheapest']} - Last: {counts['last']}")
            print(f"VENDEDORES Cost based: {counts['cost_based']} - Greedy: {counts['greedy']} - Competence: {counts['competence']}")
        
        
    def presentation(self, verbose=False, resume=False):
        
        self.description(False)
        
        if resume:
        
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2,2)
            fig.subplots_adjust(left=0, bottom=0, right=1.2, top=1.2, wspace=0.15)
            
            ax1.plot(self.report["price"])
            ax1.set_title("Precio transacción")
            ax1.grid()
            
            ax2.plot(self.report["purchases"])
            ax2.set_title("Ventas diarias")
            ax2.grid()
            
            ax3.plot(self.report["vendor_dead"][:-1])
            ax3.set_title("Vendedores sin stock")
            ax3.grid()
            
            counts = self.counts
            ax4.text(0.35,0.9, "SIMULACIÓN", fontsize=14)
            ax4.text(0.05,0.7, "COMPRADORES", fontsize=12)
            ax4.text(0.05,0.6,f"M: {counts['mean']} - C: {counts['cheapest']} - L: {counts['last']}",fontsize=12)
            ax4.text(0.05,0.5, "VENDEDORES",fontsize=12)
            ax4.text(0.05,0.4,f"COST: {counts['cost_based']} - GREED: {counts['greedy']} - COMP: {counts['competence']}", fontsize=12)
            ax4.set_axis_off()
            plt.show()

        
        if verbose:
            
            # Analisis rapido
            print("Compradores")
            for buyer in self.buyers:
                print(buyer.ID, round(buyer.money,1), round(buyer.ref_price,1), buyer.product)
            
            print("Vendedores")
            for vendor in self.vendors:
                print(vendor.ID, vendor.stock, round(vendor.price,1))
        
        profits = 0
        for vendor in self.vendors:
            profits += vendor.profit
        
        self.profits = round(profits,2)
        self.purchases = sum(self.report['purchases'])
        
        if resume:
            print(f"Total ventas: {self.purchases}")
            print(f"Ganancias: {self.profits}")
        
#############################################################################
# PROCEDIMIENTO

def run_multiple(n):
    
    b_type = ["mean","cheapest","last"]
    v_type=["cost_based","greedy","competence"]

    
    simulations = []
    super_report = []
    
    for i in range(n):
        
        sim = Simulation(n_buyers=50,n_vendors=12,days=25, 
                         b_type =b_type,
                         v_type=v_type)

        sim.process()
        sim.presentation(False,False)
        
        info = {"index":i,
                "cost_based":sim.counts.get("cost_based",0),
                "greedy":sim.counts.get("greedy",0),
                "competence":sim.counts.get("competence",0),
                "mean":sim.counts.get("mean",0),
                "cheapest":sim.counts.get("cheapest",0),
                "last":sim.counts.get("last",0),
                "Purchases":sim.purchases,
                "Profits":sim.profits}
        
        super_report.append(info)
    
        simulations.append(sim)
    
    super_report = pd.DataFrame(super_report)

    return simulations, super_report

def plot_prices(selected, title=None):
    
    colors = {"cost_based":"g",
              "greedy":"r",
              "competence":"b",
              "price":"k"}
    
    for vendor in selected.vendors:
        plt.plot(vendor.prices,color=colors[vendor.type])


    plt.plot(selected.report["price"], color=colors["price"],lw=2)
    if title is not None:
        plt.title(title)
    plt.grid()
    plt.show()
    

simulations, super_report = run_multiple(1000)
plt.title("Compras / Ganancias")
plt.plot(super_report["Purchases"],super_report["Profits"], 'o')
plt.grid()
plt.show()

simulations.sort(key = lambda x: x.purchases, reverse=True)
print("Simulación con más ventas")
simulations[0].presentation(False,True)

selected = simulations[0]
plot_prices(selected, "Más ventas")

print("Simulación con menos ventas")
simulations[-1].presentation(False,True)

selected = simulations[-1]
plot_prices(selected, "Menos ventas")

simulations.sort(key = lambda x: x.profits, reverse=True)
print("Simulación donde los vendedores han capturado más ganacias")
simulations[0].presentation(False,True)

selected = simulations[0]
plot_prices(selected, "Más ganancias")

print("Simulación donde los vendedores han capturado menos ganacias")
simulations[-1].presentation(False,True)

selected = simulations[-1]
plot_prices(selected, "Menos ganancias")


selected = simulations[random.randint(0, 1000)]
selected.presentation(False,True)
