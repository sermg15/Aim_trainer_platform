using System;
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
    [SerializeField] private InputManager inputManager;
    [SerializeField] private HUDController hudController;
    [SerializeField] private PlayerManager playerManager;

    private bool isPaused = false;
    private bool inGame;

    public bool IsPaused => isPaused;
    public bool InGame => inGame;

    // Event to notify when the game has ended
    public event System.Action OnGameEnded;

    // Reference to Game Data script
    private GameData gameData = new GameData();
    public GameData GameData => gameData;

    // Check time while game is running
    private float gameStartTime;

    public bool CanStartGame =>
        playerManager != null &&
        playerManager.HasSelectedPlayer &&
        Guid.TryParse(playerManager.CurrentPlayer.Id, out Guid id) &&
        id != Guid.Empty;

    private void Awake()
    {
        targetManager.OnGameFinished += EndGame;
        targetManager.OnTargetSpawned += HandleTargetSpawned;
        targetManager.OnTargetHit += HandleTargetHit;
        targetManager.OnTargetTimeout += HandleTargetTimeout;
        inputManager.OnMissedClick += HandleTargetMiss;

        inGame = false;
        isPaused = false;
    }

    public void StartGame(GameSettings settings)
    {
        if (!CanStartGame)
        {
            Debug.LogError("Cannot start game without a valid player.");
            return;
        }

        string playerId = playerManager.CurrentPlayer.Id;

        Time.timeScale = 1f;
        isPaused = false;
        inGame = true;
        gameStartTime = Time.time;

        targetManager.maxTargets = settings.maxTargets;
        targetManager.targetSizeMultiplier = settings.targetSize;

        gameData.Reset(settings.maxTargets);

        sessionRecorder.StartSession(playerId, targetManager.maxTargets, targetManager.maxLifetime, settings.targetSize);

        targetManager.StartGame();

        Debug.Log("Targets set to: " + targetManager.maxTargets);

        Debug.Log($"Game started by: {playerManager.CurrentPlayer.Username}" + $" | Player ID: {playerId}");
    }

    public void Update()
    {
        if (!inGame || isPaused)
            return;

        gameData.elapsedTimeSeconds = Time.time - gameStartTime;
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

        CalculateFinalGameData();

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

    private void HandleTargetSpawned(int currentTarget)
    {
        gameData.currentTarget = currentTarget;
    }

    private void HandleTargetHit()
    {
        gameData.hits++;
    }

    private void HandleTargetTimeout()
    {
        gameData.timeouts++;
    }

    private void HandleTargetMiss()
    {
        gameData.missedClicks++;
    }

    private void CalculateFinalGameData()
    {
        int totalClicks = gameData.hits + gameData.missedClicks;

        gameData.accuracy = totalClicks > 0 ? (float)gameData.hits / totalClicks * 100f : 0f;
        gameData.averageReactionMs = sessionRecorder.GetAverageReactionTime();
        gameData.bestReactionMs = sessionRecorder.GetBestReactionTime();
    }

    private void OnDestroy()
    {
        targetManager.OnGameFinished -= EndGame;
        targetManager.OnTargetSpawned -= HandleTargetSpawned;
        targetManager.OnTargetHit -= HandleTargetHit;
        targetManager.OnTargetTimeout -= HandleTargetTimeout;
        inputManager.OnMissedClick -= HandleTargetMiss;
    }
}
