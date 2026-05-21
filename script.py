import asyncio
from pyscript import document, window
from pyodide.ffi import create_proxy

p, m, s = [], [], []
steps_data = {}
n = 0

def setup_m_table():
    table = document.querySelector("#mcmTable")
    table.innerHTML = ""
    header = "<tr><th></th>"
    for j in range(1, n+1):
        header += f"<th>C{j}</th>"
    table.innerHTML += header + "</tr>"

    for i in range(1, n+1):
        row = f"<tr><th>R{i}</th>"
        for j in range(1, n+1):
            if i == j:
                row += f"<td class='diag'>0</td>"
            else:
                row += f"<td id='m-{i}-{j}' onclick='cellClick({i},{j})'>•</td>"
        table.innerHTML += row + "</tr>"

def setup_s_table():
    table = document.querySelector("#sTable")
    table.innerHTML = ""
    header = "<tr><th></th>"
    for j in range(1, n+1):
        header += f"<th>C{j}</th>"
    table.innerHTML += header + "</tr>"

    for i in range(1, n+1):
        row = f"<tr><th>R{i}</th>"
        for j in range(1, n+1):
            if i >= j:
                row += "<td>0</td>"
            else:
                row += f"<td id='s-{i}-{j}'>•</td>"
        table.innerHTML += row + "</tr>"

async def calculate_cell(i, j):
    cell = document.querySelector(f"#m-{i}-{j}")
    cell.classList.add("active")
    min_cost = float("inf")
    steps = []

    for k in range(i, j):
        cost = m[i][k] + m[k+1][j] + p[i-1]*p[k]*p[j]
        steps.append({
            "k": k,
            "cost": cost,
            "formula": f"m[{i},{k}] + m[{k+1},{j}] + {p[i-1]}×{p[k]}×{p[j]}"
        })
        if cost < min_cost:
            min_cost = cost
            s[i][j] = k

    m[i][j] = min_cost
    steps_data[f"{i}-{j}"] = steps

    await asyncio.sleep(0.5)
    cell.innerText = min_cost
    cell.classList.remove("active")
    cell.classList.add("done")

    document.querySelector(f"#s-{i}-{j}").innerText = s[i][j]


async def start(event):
    global p, m, s, n, steps_data

    p = [int(x) for x in document.querySelector("#inputDims").value.split(",")]
    n = len(p) - 1
    m = [[0]*(n+1) for _ in range(n+1)]
    s = [[0]*(n+1) for _ in range(n+1)]
    steps_data = {}

    setup_m_table()
    setup_s_table()

    for length in range(2, n+1):
        for i in range(1, n-length+2):
            j = i + length - 1
            await calculate_cell(i, j)

    document.querySelector("#finalResult").innerText = get_parens(1, n)


def cell_click(i, j):
    panel = document.querySelector("#calculationSteps")
    panel.innerHTML = f"<h4>m[{i},{j}]</h4>"
    for step in steps_data.get(f"{i}-{j}", []):
        panel.innerHTML += f"""
        <div class='step'>
            <b>k={step['k']}</b> → {step['cost']} <br>
            <small>{step['formula']}</small>
        </div>
        """

def get_parens(i, j):
    if i == j:
        return f"A{i}"
    return f"({get_parens(i, s[i][j])}{get_parens(s[i][j]+1, j)})"

document.querySelector("#startBtn").onclick = create_proxy(start)
window.cellClick = create_proxy(cell_click)
