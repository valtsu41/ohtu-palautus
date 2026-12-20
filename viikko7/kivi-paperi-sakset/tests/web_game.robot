*** Settings ***
Documentation     Robot Framework acceptance tests for the Kivi-paperi-sakset web app.
Library           resources/WebGameLibrary.py
Suite Setup       Start Web Server
Suite Teardown    Stop Web Server

*** Test Cases ***
Homepage Serves The Game Interface
    ${page}=    Get Page
    Should Be Equal As Integers    ${page}[status]    200
    Should Contain    ${page}[body]    Kivi. Paperi.
    Should Contain    ${page}[body]    Oppiva AI
    Should Contain    ${page}[body]    Kaksinpeli

Pass And Play Uses The In-Page Move Picker
    ${page}=    Get Page
    Should Contain    ${page}[body]    id="turn-handoff"
    ${script}=    Get Page    /app.js
    Should Contain    ${script}[body]    Pelaaja 2, valitse siirtosi
    Should Not Contain    ${script}[body]    window.prompt

New Game Supports Every Mode
    FOR    ${mode}    IN    human    ai    advanced
        ${game}=    Create Game    ${mode}
        Should Not Be Empty    ${game}[id]
        Should Be Equal As Integers    ${game}[score][player]    0
        Should Be Equal As Integers    ${game}[score][opponent]    0
        Should Be Equal As Integers    ${game}[score][draws]    0
    END

Human Game Tracks Wins Draws And Losses
    ${game}=    Create Game    human
    Should Be Equal    ${game}[finished]    ${False}
    Should Be Equal    ${game}[winner]    ${None}
    ${win}=    Play Round    ${game}[id]    k    s
    Should Be Equal As Integers    ${win}[status]    200
    Should Be Equal    ${win}[body][round][result]    win
    Should Be Equal As Integers    ${win}[body][score][player]    1

    ${draw}=    Play Round    ${game}[id]    p    p
    Should Be Equal    ${draw}[body][round][result]    draw
    Should Be Equal As Integers    ${draw}[body][score][draws]    1

    ${loss}=    Play Round    ${game}[id]    s    k
    Should Be Equal    ${loss}[body][round][result]    loss
    Should Be Equal As Integers    ${loss}[body][score][opponent]    1
    Length Should Be    ${loss}[body][rounds]    3

AI Modes Return A Valid Opponent Move
    FOR    ${mode}    IN    ai    advanced
        ${game}=    Create Game    ${mode}
        ${result}=    Play Round    ${game}[id]    k
        Should Be Equal As Integers    ${result}[status]    200
        Should Contain    kps    ${result}[body][round][opponent]
        ${total}=    Evaluate    ${result}[body][score][player] + ${result}[body][score][opponent] + ${result}[body][score][draws]
        Should Be Equal As Integers    ${total}    1
    END

Invalid Moves Are Rejected
    ${game}=    Create Game    human
    ${result}=    Play Round    ${game}[id]    x    k
    Should Be Equal As Integers    ${result}[status]    400
    Should Contain    ${result}[body][error]    Valitse kivi

Game Ends When Player Has Three Wins And A Two-Point Lead
    ${game}=    Create Game    human
    FOR    ${round}    IN RANGE    2
        ${result}=    Play Round    ${game}[id]    k    s
    END
    ${result}=    Play Round    ${game}[id]    s    k
    Should Be Equal As Integers    ${result}[body][score][player]    2
    Should Be Equal As Integers    ${result}[body][score][opponent]    1
    Should Be Equal    ${result}[body][finished]    ${False}
    ${result}=    Play Round    ${game}[id]    k    s
    Should Be Equal As Integers    ${result}[body][score][player]    3
    Should Be Equal As Integers    ${result}[body][score][opponent]    1
    Should Be Equal    ${result}[body][finished]    ${True}
    Should Be Equal    ${result}[body][winner]    player
    ${after_game}=    Play Round    ${game}[id]    k    s
    Should Be Equal As Integers    ${after_game}[status]    409

Game Ends When Opponent Has Three Wins And A Two-Point Lead
    ${game}=    Create Game    human
    FOR    ${round}    IN RANGE    2
        ${result}=    Play Round    ${game}[id]    s    k
    END
    ${result}=    Play Round    ${game}[id]    k    s
    Should Be Equal As Integers    ${result}[body][score][player]    1
    Should Be Equal As Integers    ${result}[body][score][opponent]    2
    Should Be Equal    ${result}[body][finished]    ${False}
    ${result}=    Play Round    ${game}[id]    s    k
    Should Be Equal As Integers    ${result}[body][score][opponent]    3
    Should Be Equal As Integers    ${result}[body][score][player]    1
    Should Be Equal    ${result}[body][finished]    ${True}
    Should Be Equal    ${result}[body][winner]    opponent

Game Continues At Three Wins Without A Two-Point Lead
    ${game}=    Create Game    human
    FOR    ${round}    IN RANGE    2
        ${result}=    Play Round    ${game}[id]    k    s
    END
    FOR    ${round}    IN RANGE    2
        ${result}=    Play Round    ${game}[id]    s    k
    END
    ${result}=    Play Round    ${game}[id]    k    s
    Should Be Equal As Integers    ${result}[body][score][player]    3
    Should Be Equal As Integers    ${result}[body][score][opponent]    2
    Should Be Equal    ${result}[body][finished]    ${False}
    ${result}=    Play Round    ${game}[id]    k    s
    Should Be Equal As Integers    ${result}[body][score][player]    4
    Should Be Equal As Integers    ${result}[body][score][opponent]    2
    Should Be Equal    ${result}[body][finished]    ${True}

Draws Do Not Count Toward The Win Threshold
    ${game}=    Create Game    human
    FOR    ${round}    IN RANGE    6
        ${result}=    Play Round    ${game}[id]    k    k
    END
    Should Be Equal As Integers    ${result}[body][score][draws]    6
    Should Be Equal    ${result}[body][finished]    ${False}
