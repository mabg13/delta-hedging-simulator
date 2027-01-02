import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from statistics import NormalDist

norm = NormalDist()

def prix_delta_call(S, K, r, T, v):
  S = max(S, 0.01)
  T = max(T, 1e-9)
  v = v/100
  r = r/100
  d1 = (np.log(S/K)+(r+(v**2)/2)*T)/(v*T**(1/2))
  d2 = d1 - v*T**(1/2)
  D = norm.cdf(d1)
  C = S*D-K*np.exp(-r*T)*norm.cdf(d2)
  return float(C), float(D)


def gamma_call(S, K, r, T, v):
  S = max(S, 0.01)
  T = max(T, 1e-9)
  v = v/100
  r = r/100
  d1 = (np.log(S/K)+(r+(v**2)/2)*T)/(v*T**(1/2))
  return norm.pdf(d1)/(S*v*(T**(1/2)))


def vega_call(S, K, r, T, v):
  S = max(S, 0.01)
  T = max(T, 1e-9)
  v = v/100
  r = r/100
  d1 = (np.log(S/K)+(r+(v**2)/2)*T)/(v*T**(1/2))
  return norm.pdf(d1)*S*np.sqrt(T) / 100


def theta_call(S, K, r, T, v):
  S = max(S, 0.01)
  T = max(T, 1e-9)
  v = v/100
  r = r/100
  d1 = (np.log(S/K)+(r+(v**2)/2)*T)/(v*T**(1/2))
  d2 = d1 - v*T**(1/2)
  theta = (1/252)*(-(S*norm.pdf(d1)*v/2/np.sqrt(T))-(r*K*norm.cdf(d2)*np.exp(-r*T)))
  return theta


def prix_BS(S0, r, v, j):
  S = []
  S.append(S0)
  r = r/100
  v = v/100
  dt = 1/252
  for i in range(j):
    Z = np.random.normal()
    A = S[-1] * np.exp((r-(v**2)/2)*dt+v*(dt**(1/2))*Z)
    S.append(float(A))
  return S


def position(nombre_de_call, S, K, r, v, T, frais):
  (C, D) = prix_delta_call(S, K, r, T, v)
  p_call = C * nombre_de_call
  actions = D * nombre_de_call
  p_action = actions * S
  achat = actions * S
  caisse = C * nombre_de_call - achat - abs(achat*frais/100)
  portefeuille = caisse + p_action - p_call
  return actions, portefeuille, caisse


def PnL_jour(caisse, actions_veille, nombre_de_call, S, r, v, T, K, frais):
  caisse += caisse * r / 252 / 100
  (C, D) = prix_delta_call(S, K, r, T, v)
  actions = actions_veille - D * nombre_de_call
  caisse += actions * S - abs(actions*S*frais/100)
  PnL = caisse + D * nombre_de_call * S - C * nombre_de_call
  return PnL, caisse, D * nombre_de_call


def projet_PnL(L, nombre_de_call, r, v, T, K, frais, freq):
  (actions, portefeuille, caisse) = position(nombre_de_call, L[0], K, r, v, T, frais)
  P = [portefeuille]
  A = [actions]
  for i in range(1, len(L)):
    if i % freq == 0:
      (PnL, caisse, actions) = PnL_jour(caisse, actions, nombre_de_call, L[i], r, v, T-(i/252), K, frais)
      P.append(PnL)
      A.append(actions)
    else:
      (C, D) = prix_delta_call(L[i], K, r, T-(i/252), v)
      caisse += caisse * r / 252 / 100
      PnL = caisse + actions * L[i] - C * nombre_de_call
      P.append(PnL)
      A.append(actions)
  return P, A


def no_hedging(L, nombre_de_call, r, v, T, K):
  (C, D) = prix_delta_call(L[0], K, r, T, v)
  caisse = nombre_de_call * C
  j = len(L) - 1
  for i in range(j):
    caisse += ((1/252) * r / 100) * caisse
  (C, D) = prix_delta_call(L[-1], K, r, T-(j/252), v)
  P = caisse - nombre_de_call * C
  return P


def scenarios(S, j, nombre_de_call, r, v, v_reel, T, K, frais, freq1, freq2, n):
  L_freq1 = []
  L_freq2 = []
  L_no_hedging = []

  for i in range(n):
    prix = prix_BS(S, r, v_reel, j)
    L_freq1.append(projet_PnL(prix, nombre_de_call, r, v, T, K, frais, freq1)[0][-1])
    L_freq2.append(projet_PnL(prix, nombre_de_call, r, v, T, K, frais, freq2)[0][-1])
    L_no_hedging.append(no_hedging(prix, nombre_de_call, r, v, T, K))

  return (np.mean(L_freq1), np.std(L_freq1)), (np.mean(L_freq2), np.std(L_freq2)), (np.mean(L_no_hedging), np.std(L_no_hedging))


def tableau(L, nombre_de_call, r, v, T, K, frais, freq):
  lignes = []
  (PnL, A) = projet_PnL(L, nombre_de_call, r, v, T, K, frais, freq)
  for i in range(len(L)):
    (C, D) = prix_delta_call(L[i], K, r, T-(i/252), v)
    G = gamma_call(L[i], K, r, T-(i/252), v)
    Veg = vega_call(L[i], K, r, T-(i/252), v)
    lignes.append([i, L[i], A[i], C*nombre_de_call, D, G, Veg, PnL[i]])
  return pd.DataFrame(lignes, columns=["Day", "Stock price", "Shares held", "Value of the calls", "Delta", "Gamma", "Vega", "P&L"])


def explication(L, nombre_de_call, r, v, T, K, frais, freq):
  lignes = []
  (PnL, A) = projet_PnL(L, nombre_de_call, r, v, T, K, frais, freq)
  for i in range(1, len(L)):
    (C, D) = prix_delta_call(L[i-1], K, r, T-((i-1)/252), v)
    G = gamma_call(L[i-1], K, r, T-((i-1)/252), v)
    theta = theta_call(L[i-1], K, r, T-((i-1)/252), v)
    caisse = PnL[i-1] - A[i-1]*L[i-1] + C*nombre_de_call
    variation = PnL[i]-PnL[i-1]
    dS = L[i] - L[i-1]
    delta = (A[i-1]-nombre_de_call*D)*dS
    gamma = -0.5*nombre_de_call*G*dS**2
    temps = -nombre_de_call*theta
    interet = caisse*r/252/100
    f = -abs((A[i]-A[i-1])*frais*L[i]/100)
    reste = variation - delta - gamma - temps - interet - f
    lignes.append([i, variation, delta, gamma, temps, interet, f, reste])
  return pd.DataFrame(lignes, columns=["Day", "Change in P&L", "Delta", "Gamma", "Time", "Interest", "Fees", "Unexplained"])


def nuage(S, j, nombre_de_call, r, v, v_reel, T, K, frais, freq, n):
  A = []
  P = []
  P_f = []
  P_s = []
  for i in range(n):
    prix = prix_BS(S, r, v_reel, j)
    A.append(prix[-1])
    P.append(projet_PnL(prix, nombre_de_call, r, v, T, K, frais, 1)[0][-1])
    P_f.append(projet_PnL(prix, nombre_de_call, r, v, T, K, frais, freq)[0][-1])
    P_s.append(no_hedging(prix, nombre_de_call, r, v, T, K))
  return A, P, P_f, P_s


st.title("Hedging Frequency Calculator")
st.write("A trader sold 10,000 calls and hedges them with the stock. How often should they rebalance?")

v_reel = st.slider("Realised volatility of the stock (%)", 10, 40, 20)
freq = st.slider("Rebalance every ... days", 2, 10, 5)
frais = st.slider("Trading fee (% of each order)", 0.0, 0.3, 0.1, 0.05)

st.header("Risk and cost over 1,000 months")

np.random.seed(10)
(quotidien, autre, jamais) = scenarios(100, 21, 10000, 2, 20, v_reel, 1, 100, frais, 1, freq, 1000)

lignes = [["Daily", round(quotidien[0]), round(quotidien[1])],
          [f"Every {freq} days", round(autre[0]), round(autre[1])],
          ["No hedge", round(jamais[0]), round(jamais[1])]]
st.dataframe(pd.DataFrame(lignes, columns=["Hedging", "Average P&L ($)", "Standard deviation ($)"]), hide_index=True)

gain_jamais = 1 - quotidien[1] / jamais[1]
gain_autre = 1 - quotidien[1] / autre[1]
st.metric("Risk removed by daily hedging, compared with no hedge", f"{gain_jamais:.0%}")
st.metric(f"Risk removed by daily hedging, compared with every {freq} days", f"{gain_autre:.0%}")

st.header("P&L against the stock price")
np.random.seed(10)
(prix_final, p_daily, p_freq, p_sans) = nuage(100, 21, 10000, 2, 20, v_reel, 1, 100, frais, freq, 1000)

fig, ax = plt.subplots()
ax.scatter(prix_final, p_sans, s=6, label="No hedge")
ax.scatter(prix_final, p_freq, s=6, label=f"Every {freq} days")
ax.scatter(prix_final, p_daily, s=6, label="Daily")
ax.set_xlabel("Stock price after 21 days ($)")
ax.set_ylabel("P&L after 21 days ($)")
ax.legend()
st.pyplot(fig)


st.header("One month, day by day")
mois = st.number_input("Which of the 1,000 months?", 1, 1000, 10)

np.random.seed(10)
for i in range(mois):
  L = prix_BS(100, 2, v_reel, 21)

fig, ax = plt.subplots()
ax.plot(projet_PnL(L, 10000, 2, 20, 1, 100, frais, 1)[0], label="Daily")
ax.plot(projet_PnL(L, 10000, 2, 20, 1, 100, frais, freq)[0], label=f"Every {freq} days")
ax.set_xlabel("Day")
ax.set_ylabel("P&L ($)")
ax.legend()
st.pyplot(fig)

choix = st.radio("Strategy shown in the tables", ["Daily", f"Every {freq} days"])

if choix == "Daily":
  freq_tab = 1
else:
  freq_tab = freq

st.subheader("Where the P&L comes from")
st.dataframe(explication(L, 10000, 2, 20, 1, 100, frais, freq_tab).round(0), hide_index=True)

st.subheader("Position and Greeks")
st.dataframe(tableau(L, 10000, 2, 20, 1, 100, frais, freq_tab).round(4), hide_index=True)
