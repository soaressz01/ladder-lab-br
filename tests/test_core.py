from ladder_lab import PLC, partida_direta, reversao_intertravada


def test_selo_segura_motor_apos_soltar_start():
    plc = PLC()
    rungs = partida_direta()

    plc.set_input("Start", True)
    assert plc.scan(rungs)["Motor"] is True

    # Solta o Start: o contato do próprio motor (selo) segura a bobina.
    plc.set_input("Start", False)
    assert plc.scan(rungs)["Motor"] is True
    assert plc.scan(rungs)["Motor"] is True


def test_stop_desliga_e_nao_relida_sozinho():
    plc = PLC()
    rungs = partida_direta()

    plc.set_input("Start", True)
    plc.scan(rungs)
    plc.set_input("Start", False)
    plc.scan(rungs)

    plc.set_input("Stop", True)
    assert plc.scan(rungs)["Motor"] is False

    plc.set_input("Stop", False)
    assert plc.scan(rungs)["Motor"] is False


def test_intertravamento_impede_avanco_e_reverso_juntos():
    plc = PLC()
    rungs = reversao_intertravada()

    plc.set_input("StartAvanco", True)
    out = plc.scan(rungs)
    plc.set_input("StartAvanco", False)
    out = plc.scan(rungs)
    assert out["Avanco"] is True
    assert out["Reverso"] is False

    # Tentar o reverso com o avanço ligado: o NF do Avanco bloqueia.
    plc.set_input("StartReverso", True)
    out = plc.scan(rungs)
    assert out["Avanco"] is True
    assert out["Reverso"] is False


def test_ton_so_liga_depois_do_tempo():
    plc = PLC()
    assert plc.ton("T1", True, preset_ms=1000, dt_ms=400) is False
    assert plc.ton("T1", True, preset_ms=1000, dt_ms=400) is False
    assert plc.ton("T1", True, preset_ms=1000, dt_ms=400) is True
    # Desligar a entrada zera o temporizador.
    assert plc.ton("T1", False, preset_ms=1000, dt_ms=400) is False
    assert plc.ton("T1", True, preset_ms=1000, dt_ms=400) is False


def test_tof_segura_saida_apos_desligar():
    plc = PLC()
    assert plc.tof("T2", True, preset_ms=500, dt_ms=100) is True
    assert plc.tof("T2", False, preset_ms=500, dt_ms=300) is True
    assert plc.tof("T2", False, preset_ms=500, dt_ms=300) is False


def test_ctu_conta_bordas_e_reseta():
    plc = PLC()
    assert plc.ctu("C1", True, preset=3) is False
    # Entrada continua ligada: não conta de novo (só borda de subida).
    assert plc.ctu("C1", True, preset=3) is False
    plc.ctu("C1", False, preset=3)
    assert plc.ctu("C1", True, preset=3) is False
    plc.ctu("C1", False, preset=3)
    assert plc.ctu("C1", True, preset=3) is True
    assert plc.ctu("C1", False, preset=3, reset=True) is False
