"""Расчёт проводимости нанопоры и построение её вольт-амперной характеристики."""

import numpy as np
import plotly.graph_objects as go
import pandas as pd


# Удельные проводимости водных растворов при 25 °C, См/м.
# Между приведёнными концентрациями применяется линейная интерполяция.
conductivity_db = {
	"KCl": {0.001: 0.0147, 0.01: 0.141, 0.1: 1.288, 1.0: 11.17},
	"NaCl": {0.001: 0.0124, 0.01: 0.118, 0.1: 1.067, 1.0: 8.50},
}


def calculate_nanopore(
	solution_type,
	concentration_M,
	diameter_nm,
	length_nm,
	voltage_min_mV,
	voltage_max_mV,
	steps,
	voltage_test_mV,
) -> dict:
	"""Рассчитать электрические параметры нанопоры и её вольт-амперную характеристику."""
	extrapolation_warning = (
		concentration_M < 0.001
		or concentration_M > max(conductivity_db[solution_type].keys())
	)
	# numpy.interp возвращает граничное значение, если концентрация выходит
	# за диапазон табличных данных.
	concentrations = sorted(conductivity_db[solution_type].keys())
	sigma = float(
		np.interp(
			concentration_M,
			concentrations,
			[conductivity_db[solution_type][c] for c in concentrations],
		)
	)

	# Переводим геометрические размеры из нанометров в метры.
	d_m = diameter_nm * 1e-9
	l_m = length_nm * 1e-9

	# Суммарная проводимость с учётом сопротивления канала и сопротивления доступа.
	G = sigma * ((4 * l_m) / (np.pi * d_m**2) + 1 / d_m) ** (-1)
	R_ohm = 1 / G

	# Оцениваем длину Дебая и влияние двойного электрического слоя.
	lambda_D_nm = 0.304 / np.sqrt(concentration_M)
	debye_warning = diameter_nm < 10 * lambda_D_nm

	# Ток при заданном тестовом напряжении.
	I_test_A = G * (voltage_test_mV * 1e-3)
	I_test_nA = I_test_A * 1e9

	# Линейная ВАХ в заданном диапазоне напряжений.
	V_mV = np.linspace(voltage_min_mV, voltage_max_mV, steps)
	I_nA = G * (V_mV * 1e-3) * 1e9
	df = pd.DataFrame({"V_mV": V_mV, "I_nA": I_nA})

	return {
		"sigma": sigma,
		"R_ohm": R_ohm,
		"G_S": G,
		"G_nS": G * 1e9,
		"I_test_nA": I_test_nA,
		"lambda_D_nm": lambda_D_nm,
		"debye_warning": debye_warning,
		"extrapolation_warning": extrapolation_warning,
		"df": df,
	}


if __name__ == "__main__":
	# Параметры демонстрационного расчёта.
	solution_type = "KCl"
	concentration_M = 0.5
	diameter_nm = 10
	length_nm = 20
	voltage_min_mV = -200
	voltage_max_mV = 200
	voltage_test_mV = 100

	results = calculate_nanopore(
		solution_type=solution_type,
		concentration_M=concentration_M,
		diameter_nm=diameter_nm,
		length_nm=length_nm,
		voltage_min_mV=voltage_min_mV,
		voltage_max_mV=voltage_max_mV,
		steps=401,
		voltage_test_mV=voltage_test_mV,
	)

	# Печатаем основные результаты расчёта в удобном для чтения виде.
	print("Расчёт нанопоры")
	print("-" * 40)
	print(f"Раствор:                  {solution_type}, {concentration_M:g} М")
	print(f"Удельная проводимость:    {results['sigma']:.4g} См/м")
	print(f"Сопротивление:            {results['R_ohm'] / 1e6:.4g} МОм")
	print(f"Проводимость нанопоры:    {results['G_nS']:.4g} нСм")
	print(f"Ток при {voltage_test_mV:g} мВ:         {results['I_test_nA']:.4g} нА")
	print(f"Длина Дебая:              {results['lambda_D_nm']:.4g} нм")
	if results["debye_warning"]:
		print("Предупреждение: диаметр меньше 10 длин Дебая.")

	# Строим ВАХ, отмечая тестовую точку и вертикальную линию напряжения.
	fig = go.Figure()
	fig.add_trace(
		go.Scatter(
			x=results["df"]["V_mV"],
			y=results["df"]["I_nA"],
			mode="lines",
			name="ВАХ нанопоры",
		)
	)
	fig.add_trace(
		go.Scatter(
			x=[voltage_test_mV],
			y=[results["I_test_nA"]],
			mode="markers",
			marker={"color": "red", "size": 10},
			name="Тестовая точка",
		)
	)
	fig.add_vline(x=voltage_test_mV, line_dash="dash", line_color="red")
	fig.update_layout(
		title="Вольт-амперная характеристика нанопоры",
		xaxis_title="Напряжение, мВ",
		yaxis_title="Ток, нА",
		template="plotly_white",
	)
	fig.write_html("iv_curve.html")
	print("График сохранён в iv_curve.html")
