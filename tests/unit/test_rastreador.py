"""U9 — rastreador: IDs persistem; nascimento e morte (max_age) corretos; IDs únicos; FN4 (extrações = nascimentos +
⌊duração/K⌋ por trilha contínua)."""
import numpy as np

from frpi.track import Rastreador, iou_matriz


def caixa(x, y=100, l=50):
    return [x, y, x + l, y + l]


def test_iou_matriz():
    m = iou_matriz(np.array([caixa(0)], np.float32), np.array([caixa(0), caixa(25), caixa(500)], np.float32))
    assert np.isclose(m[0, 0], 1) and np.isclose(m[0, 1], 1250 / 3750) and m[0, 2] == 0


def test_id_persiste_e_unico():
    r = Rastreador()
    ids = []
    for q in range(20):  # dois rostos andando 5 px por quadro, longe um do outro
        out = r.atualizar(q, [caixa(10 + 5 * q), caixa(400 + 5 * q)])
        ids.append([t for t, _, _ in out])
    assert all(i == ids[0] for i in ids) and len(set(ids[0])) == 2
    assert r.nascimentos == 2


def test_morte_por_max_age_e_renascimento():
    r = Rastreador(max_age=5)
    t0 = r.atualizar(0, [caixa(100)])[0][0]
    for q in range(1, 6):  # 5 quadros sem detecção: ainda viva
        r.atualizar(q, [])
    assert t0 in r.ativas
    assert r.atualizar(6, [caixa(100)])[0][0] == t0  # volta dentro do max_age
    for q in range(7, 13):  # 6 quadros sem detecção: morre
        r.atualizar(q, [])
    assert t0 not in r.ativas and r.encerradas[-1].tid == t0
    t1 = r.atualizar(13, [caixa(100)])[0][0]
    assert t1 != t0 and r.nascimentos == 2


def test_associacao_gulosa_prefere_maior_iou():
    r = Rastreador()
    a, b = [t for t, _, _ in r.atualizar(0, [caixa(100), caixa(140)])]
    out = r.atualizar(1, [caixa(142), caixa(98)])  # ordem trocada na lista
    assert {j: t for t, j, _ in out} == {0: b, 1: a}


def test_fn4_extracoes_por_k():
    for K, dur in ((1, 30), (5, 30), (10, 31), (15, 47)):
        r = Rastreador(K=K)
        n_ext = sum(e for q in range(dur) for _, _, e in r.atualizar(q, [caixa(10 + q)]))
        assert n_ext == 1 + (dur - 1) // K  # nascimento + uma a cada K quadros
        assert r.extracoes == n_ext


def test_reiniciar_encerra_todas():
    r = Rastreador()
    r.atualizar(0, [caixa(0), caixa(300)])
    r.reiniciar()
    assert not r.ativas and len(r.encerradas) == 2
