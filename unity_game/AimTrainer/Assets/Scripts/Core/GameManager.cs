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

    // Event to notify when the game has ended
    public event System.Action OnGameEnded;

    private void Awake()
    {
        targetManager.OnGameFinished += EndGame;
        inGame = false;
        isPaused = false;
    }

    public void StartGame(GameSettings settings)
    {
        Time.timeScale = 1f;
        isPaused = false;
        inGame = true;

        targetManager.maxTargets = settings.maxTargets;
        targetManager.targetSizeMultiplier = settings.targetSize;

        sessionRecorder.StartSession(playerId, targetManager.maxTargets, targetManager.maxLifetime);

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
        isPaused = false;
        Time.timeScale = 1f;

        sessionRecorder.EndSession();

        OnGameEnded?.Invoke();
    }

    public void CancelGame()
    {
        Time.timeScale = 1f;

        isPaused = false;
        inGame = false;

        targetManager.ClearTargets();
        sessionRecorder.CancelSession();
    }

    private void OnDestroy()
    {
        targetManager.OnGameFinished -= EndGame;
    }
}
