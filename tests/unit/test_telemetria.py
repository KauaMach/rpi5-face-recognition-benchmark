"""U11 — leitura da telemetria com saídas reais do `vcgencmd` copiadas do Pi (inventário de 28/11/2026)."""
import pytest

from frpi.telemetry import vcgencmd as vc

# Saída real de `vcgencmd pmic_read_adc` no Pi 5 do estudo (docs/pi5/inventario-2026-11-28.txt, pasta do TCC).
PMIC_REAL = """\
   3V7_WL_SW_A current(0)=0.09661707A
     3V3_SYS_A current(1)=0.08100219A
     1V8_SYS_A current(2)=0.18249890A
    DDR_VDD2_A current(3)=0.01366302A
    DDR_VDDQ_A current(4)=0.00000000A
     1V1_SYS_A current(5)=0.20982490A
      0V8_SW_A current(6)=0.34547920A
    VDD_CORE_A current(7)=1.16983000A
     3V3_DAC_A current(17)=0.00000000A
     3V3_ADC_A current(18)=0.00000000A
     0V8_AON_A current(16)=0.00341880A
        HDMI_A current(22)=0.01172160A
   3V7_WL_SW_V volt(8)=3.72297600V
     3V3_SYS_V volt(9)=3.30910500V
     1V8_SYS_V volt(10)=1.80512600V
    DDR_VDD2_V volt(11)=1.10659200V
    DDR_VDDQ_V volt(12)=0.60512760V
     1V1_SYS_V volt(13)=1.10622600V
      0V8_SW_V volt(14)=0.80366220V
    VDD_CORE_V volt(15)=0.85125680V
     3V3_DAC_V volt(20)=3.31409900V
     3V3_ADC_V volt(21)=3.31135200V
     0V8_AON_V volt(19)=0.80029220V
        HDMI_V volt(23)=5.12416000V
       EXT5V_V volt(24)=5.12416000V
        BATT_V volt(25)=0.00000000V
"""

# Pares (tensão, corrente) escritos à mão a partir das linhas acima, para conferir a soma sem usar o parser.
PARES = [
    (3.72297600, 0.09661707), (3.30910500, 0.08100219), (1.80512600, 0.18249890),
    (1.10659200, 0.01366302), (0.60512760, 0.00000000), (1.10622600, 0.20982490),
    (0.80366220, 0.34547920), (0.85125680, 1.16983000), (3.31409900, 0.00000000),
    (3.31135200, 0.00000000), (0.80029220, 0.00341880), (5.12416000, 0.01172160),
]


def test_measure_clock_real():
    assert vc.parse_measure_clock("frequency(0)=2400027136\n") == pytest.approx(2400.027136)


def test_get_throttled_real_e_bits():
    assert vc.parse_get_throttled("throttled=0x0\n") == 0
    bits = vc.bits_throttled(vc.parse_get_throttled("throttled=0x50005"))
    assert bits["subtensao"] and bits["throttling"]
    assert bits["subtensao_ocorreu"] and bits["throttling_ocorreu"]
    assert not bits["frequencia_limitada"] and not bits["limite_termico_suave"]


def test_measure_temp_real():
    assert vc.parse_measure_temp("temp=53.8'C\n") == pytest.approx(53.8)


def test_pmic_trilhos_reais():
    trilhos = vc.parse_pmic_read_adc(PMIC_REAL)
    assert len(trilhos) == 14  # 12 trilhos com corrente e tensão + EXT5V e BATT só com tensão
    assert sum(1 for t in trilhos.values() if "A" in t and "V" in t) == 12
    assert trilhos["VDD_CORE"] == {"A": pytest.approx(1.16983), "V": pytest.approx(0.8512568)}
    assert trilhos["EXT5V"] == {"V": pytest.approx(5.12416)}


def test_pmic_potencia_real():
    esperado = sum(v * a for v, a in PARES)
    assert vc.pmic_potencia_w(vc.parse_pmic_read_adc(PMIC_REAL)) == pytest.approx(esperado, rel=1e-12)


def test_saidas_invalidas():
    with pytest.raises(ValueError):
        vc.parse_measure_clock("erro")
    with pytest.raises(ValueError):
        vc.parse_get_throttled("")
    with pytest.raises(ValueError):
        vc.parse_pmic_read_adc("nada aqui")
