DECLARE
    id_c1 NUMBER;
    id_c2 NUMBER;
    id_c3 NUMBER;
    id_c4 NUMBER;
    id_j3 NUMBER;
    id_j6 NUMBER;
    id_p1 NUMBER;
BEGIN
    INSERT INTO CLUBES (nome, cidade)
    VALUES ('Capixaba FC', 'Vitória')
    RETURNING id_clube INTO id_c1;

    INSERT INTO CLUBES (nome, cidade)
    VALUES ('Serrano', 'Domingos Martins')
    RETURNING id_clube INTO id_c2;

    INSERT INTO CLUBES (nome, cidade)
    VALUES ('Litorâneo', 'Vila Velha')
    RETURNING id_clube INTO id_c3;

    INSERT INTO CLUBES (nome, cidade)
    VALUES ('Noroeste', 'Colatina')
    RETURNING id_clube INTO id_c4;

    INSERT INTO JOGADORES (nome, posicao, id_clube)
    VALUES ('João Silva', 'Goleiro', id_c1);

    INSERT INTO JOGADORES (nome, posicao, id_clube)
    VALUES ('Pedro Zagueiro', 'Zagueiro', id_c1);

    INSERT INTO JOGADORES (nome, posicao, id_clube)
    VALUES ('Lucas Atacante', 'Atacante', id_c1)
    RETURNING id_jogador INTO id_j3;

    INSERT INTO JOGADORES (nome, posicao, id_clube)
    VALUES ('Marcos Goleiro', 'Goleiro', id_c2);

    INSERT INTO JOGADORES (nome, posicao, id_clube)
    VALUES ('Paulo Volante', 'Volante', id_c2);

    INSERT INTO JOGADORES (nome, posicao, id_clube)
    VALUES ('Gabriel Meia', 'Meio-Campo', id_c2)
    RETURNING id_jogador INTO id_j6;

    INSERT INTO JOGADORES (nome, posicao, id_clube)
    VALUES ('Felipe Lateral', 'Lateral', id_c3);

    INSERT INTO JOGADORES (nome, posicao, id_clube)
    VALUES ('Diego Atacante', 'Atacante', id_c3);

    INSERT INTO JOGADORES (nome, posicao, id_clube)
    VALUES ('Bruno Goleiro', 'Goleiro', id_c4);

    INSERT INTO JOGADORES (nome, posicao, id_clube)
    VALUES ('Thiago Meia', 'Meio-Campo', id_c4);

    INSERT INTO PARTIDAS (
        id_mandante, id_visitante, rodada,
        data_partida, status, gols_mandante, gols_visitante
    )
    VALUES (
        id_c1, id_c2, 1,
        DATE '2026-10-25', 'FINALIZADA', 2, 1
    )
    RETURNING id_partida INTO id_p1;

    INSERT INTO PARTIDAS (
        id_mandante, id_visitante, rodada, data_partida, status
    )
    VALUES (
        id_c3, id_c4, 1, DATE '2026-10-26', 'ABERTA'
    );

    INSERT INTO PARTIDAS (
        id_mandante, id_visitante, rodada, data_partida, status
    )
    VALUES (
        id_c2, id_c3, 2, DATE '2026-10-28', 'ABERTA'
    );

    INSERT INTO GOLS (id_partida, id_jogador, minuto)
    VALUES (id_p1, id_j3, 15);

    INSERT INTO GOLS (id_partida, id_jogador, minuto)
    VALUES (id_p1, id_j3, 42);

    INSERT INTO GOLS (id_partida, id_jogador, minuto)
    VALUES (id_p1, id_j6, 75);
END;