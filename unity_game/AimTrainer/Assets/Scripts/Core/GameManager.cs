using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using UnityEngine;
using UnityEngine.UI;

public class GameManager : MonoBehaviour
{
    [SerializeField] private ScoreManager scoreManager;
    [SerializeField] private TargetManager targetManager;
    [SerializeField] private GameObject settingsMenu;
    [SerializeField] private SessionRecorder sessionRecorder;

    private bool isPaused = false;
    private bool inGame;

    public bool IsPaused => isPaused;
    public bool InGame => inGame;

    private const string playerId = "TestPlayer";

    private void Awake()
    {
        targetManager.OnGameFinished += EndGame;
        inGame = false;
    }

    public void StartGame(GameSettings settings)
    {
        inGame = true;

        targetManager.maxTargets = settings.maxTargets;

        sessionRecorder.StartSession(playerId, targetManager.maxTargets, targetManager.maxLifetime);

        settingsMenu.SetActive(false);
        scoreManager.resetScores();
        targetManager.StartGame();

        Debug.Log("Targets set to: " + targetManager.maxTargets);
    }

    public void PauseGame()
    {
        if (!inGame || isPaused) 
            return;

        Time.timeScale = 0f;
        isPaused = true;
    }

    public void ContinueGame()
    {
        if (!inGame || !isPaused)
            return;

        Time.timeScale = 1f;
        isPaused = false;
    }

    public void EndGame()
    {
        inGame = false;
        //scoreManager.PrintResults();
        sessionRecorder.EndSession();
        settingsMenu.SetActive(true);
    }

    public void CancelGame()
    {
        Time.timeScale = 1f;

        isPaused = false;
        inGame = false;

        StopAllCoroutines();

        targetManager.ClearTargets();
        sessionRecorder.CancelSession();
    }
}
