# -*- coding: utf-8 -*-
"""
Created on Sat Apr 25 13:17:01 2026

@author: HP
"""

import random
import numpy as np
import matplotlib.pyplot as plt
from collections import Counter

class Buyer:
    def __init__(self, ID=0, types = ["mean","cheapest","last"]):
        self.ID = ID  # Variable para diferenciar cada instancia
        self.money = 1000
        self.product = 0
        self.ref_price = -5  # El comprador ajustará el precio de referencia en la primera compra
        self.memory = []     # Variable creada para mantener los precios en la mente del comprador 
        self.visits = random.choice([1,2,3,4])
        self.cheap_ID = -1
        self.type = random.choice(types) # Comportamiento

    def adjust_iternal_price(self,new_price, ID=0):
        if self.memory == []:
            self.memory.append(new_price)  # Guardamos el primer precio como referencia
            self.ref_price = new_price
            self.cheap_ID = ID
        else:
            self.memory.append(new_price)

        recent_memory = np.array(self.memory[-5:]) # La memoria reciente consta de los 5 últimos registros
        if self.type == "mean":
            self.ref_price = round(recent_memory.mean(),2) #Tomará el promedio.
        elif self.type == "cheapest":
            self.ref_price = round(recent_memory.min(),2) #Tomará como referencia el menor.
        elif self.type == "last":
            self.ref_price = round(recent_memory[-1],2) # Toma como referencia el último precio.
        
        
class Seller:
    def __init__(self,ID=0, types=["cost_based","greedy","competence"]):
        self.ID = ID  # Variable para diferenciar cada instancia
        self.money = 100
        self.stock = 100
        self.price = random.choice([8,9,10,11,12]) # Generamos variación inicial entre los precios de los vendedores
        self.var = random.choice([0.3, 0.5, 0.7]) # Variación de precio
        self.type = random.choice(["cost_based","greedy","competence"]) # Comportamiento
        self.sells = [0] # Servirá para almacenar el número de ventas diarias
        self.cost = 5
        self.profit = 0

    def adjust_internal_price(self, sample=None):
        if self.stock == 0:
            pass  # Si ya no hay stock queda el último precio
        else:
            
            if self.type == "cost_based":
                pass # Dado que el costo no cambia, el precio de venta no cambia.
            elif self.type == "greedy":
                avg_sales = np.mean(self.sells[-5:]) if len(self.sells) >= 5 else 4
                day_sales = self.sells[-1]
    
                if day_sales > 1.5 * avg_sales:
                    self.price += self.var  # Si vende mucho trata de subir el precio
                elif day_sales < 0.5 * avg_sales or avg_sales==0:
                    self.price -= self.var # Si vende muy poco baja el precio.
                    self.price = max(self.price, self.cost)
    
            elif self.type == "competence":
                avg_sales = np.mean(self.sells[-5:]) if len(self.sells) >= 5 else 4
                day_sales = self.sells[-1]
    
                if day_sales > 1.5 * avg_sales:
                    self.price += self.var  # Si vende mucho trata de subir el precio
                elif day_sales < 0.5 * avg_sales or avg_sales==0:
                    if sample == []:
                        pass
                    else:
                        cheapest = min(sample, key=lambda v: v.price)
                        self.price = cheapest.price # Si vende muy poco baja el precio.
            
            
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
                
                if self.vendors[buyer.cheap_ID] in sample:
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
                vendor.sells.append(0)
                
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
        
        self.profits = profits
        self.purchases = sum(self.report['purchases'])
        
        if resume:
            print(f"Total ventas: {self.purchases}")
            print(f"Ganancias: {round(profits,2)}")
        

b_type = ["mean","cheapest","last"]
v_type=["cost_based","greedy","competence"]


# Simulation 
# sim = Simulation(n_buyers=30,n_vendors=8,days=25, 
#                  b_type =b_type,
#                  v_type=v_type)

# sim.process()
# sim.description()
# sim.presentation(False,True)

def run_multiple(n):
    
    simulations = []
    
    for i in range(n):
 
        sim = Simulation(n_buyers=30,n_vendors=8,days=25, 
                         b_type =b_type,
                         v_type=v_type)

        sim.process()
        sim.presentation(False,False)
    
        simulations.append(sim)

    return simulations

simulations = run_multiple(500)

simulations.sort(key = lambda x: x.purchases, reverse=True)
print("Simulación con más ventas")
simulations[0].presentation(False,True)
print("Simulación con menos ventas")
simulations[-1].presentation(False,True)

simulations.sort(key = lambda x: x.profits, reverse=True)
print("Simulación donde los vendedores han capturado más ganacias")
simulations[0].presentation(False,True)
print("Simulación donde los vendedores han capturado menos ganacias")
simulations[-1].presentation(False,True)
