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
