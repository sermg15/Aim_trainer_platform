using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

public class MenuManager : MonoBehaviour
{
    // References to the different menu GameObjects
    [SerializeField] private GameObject mainMenu;
    [SerializeField] private GameObject loginMenu;
    [SerializeField] private GameObject registerMenu;
    [SerializeField] private GameObject settingsMenu;
    [SerializeField] private GameObject gameSummaryMenu;
    [SerializeField] private GameObject pauseMenu;
    [SerializeField] private GameObject confirmMenu;
    [SerializeField] private GameObject helpMenu;

    // Reference to HUD gameplay and gameplayArea
    [SerializeField] private GameObject gameplayHUD;
    [SerializeField] private GameObject gameplayArea;

    // Reference to the GameManager
    [SerializeField] private GameManager gameManager;

    // References to the dropdowns for game settings
    [SerializeField] private TMP_Dropdown targetsDropdown;
    [SerializeField] private TMP_Dropdown targetSizeDropdown;

    // Reference to the GameSummaryUI for updating the summary
    [SerializeField] private GameSummaryUI gameSummaryUI;

    [Header("Player Management")]
    [SerializeField] private PlayerManager playerManager;

    [Header("Register Menu")]
    [SerializeField] private TMP_InputField registerUsernameInput;
    [SerializeField] private TMP_Text registerMessage;
    [SerializeField] private Button registerButton;
    [SerializeField] private Button registerBackButton;

    [Header("Login Menu")]
    [SerializeField] private TMP_InputField loginUsernameInput;
    [SerializeField] private TMP_Text loginMessage;
    [SerializeField] private Button loginButton;
    [SerializeField] private Button loginBackButton;

    private void Awake()
    {
        gameManager.OnGameEnded += EndGame;

        // Ensure all menus are hidden at the start
        HideAllMenus();
        gameplayArea.SetActive(false);
        gameplayHUD.SetActive(false);
        ShowMainMenu();
    }
    private void HideAllMenus()
    {
        mainMenu.SetActive(false);
        loginMenu.SetActive(false);
        registerMenu.SetActive(false);
        settingsMenu.SetActive(false);
        helpMenu.SetActive(false);
        gameSummaryMenu.SetActive(false);
        pauseMenu.SetActive(false);
        confirmMenu.SetActive(false);
    }

    public void ShowMainMenu()
    {
        playerManager.ClearSelectedPlayer();

        HideAllMenus();
        mainMenu.SetActive(true);
    }

    public void ShowLoginMenu()
    {
        playerManager.ClearSelectedPlayer();
        loginMessage.text = "";

        HideAllMenus();
        loginMenu.SetActive(true);
    }

    public void ShowRegisterMenu()
    {
        registerMessage.text = "";

        HideAllMenus();
        registerMenu.SetActive(true);
    }

    public void ShowSettingsMenu()
    {
        HideAllMenus();
        settingsMenu.SetActive(true);
    }

    public void ShowHelpMenu()
    {
        HideAllMenus();
        helpMenu.SetActive(true);
    }

    public void ShowGameSummary()
    { 
        HideAllMenus();
        gameSummaryMenu.SetActive(true);
        gameSummaryUI.UpdateSummary();
    }

    public void PauseGame()
    {
        gameManager.PauseGame();
        PauseMenu();
    }

    private void PauseMenu()
    {
        HideAllMenus();
        pauseMenu.SetActive(true);
    }

    public void ConfirmMenu()
    {
        HideAllMenus();
        confirmMenu.SetActive(true);
    }

    public void CreateNewPlayer()
    {
        if (playerManager.IsBusy)
            return;

        registerMessage.text = "Creating player...";
        SetPlayerMenusInteractable(false);

        playerManager.RegisterPlayer(
            registerUsernameInput.text,
            player =>
            {
                SetPlayerMenusInteractable(true);

                registerMessage.text = "";
                registerUsernameInput.text = "";

                loginUsernameInput.text = player.Username;

                ShowLoginMenu();
            },
            error =>
            {
                SetPlayerMenusInteractable(true);
                registerMessage.text = error;
            }
        );
    }


    public void LoginPlayer()
    {
        if (playerManager.IsBusy)
            return;

        loginMessage.text = "Checking player...";
        SetPlayerMenusInteractable(false);

        playerManager.SelectPlayer(
            loginUsernameInput.text,
            player =>
            {
                SetPlayerMenusInteractable(true);
                loginMessage.text = "";

                Debug.Log(
                    $"Player selected: {player.Username} | ID: {player.Id}"
                );

                ShowSettingsMenu();
            },
            error =>
            {
                SetPlayerMenusInteractable(true);
                loginMessage.text = error;
            }
        );
    }

    private void SetPlayerMenusInteractable(bool interactable)
    {
        registerButton.interactable = interactable;
        registerBackButton.interactable = interactable;
        registerUsernameInput.interactable = interactable;

        loginButton.interactable = interactable;
        loginBackButton.interactable = interactable;
        loginUsernameInput.interactable = interactable;
    }

    public void ShowAnalysis()
    {
        Debug.Log("Showing Analysis inside Web");
        Debug.Log("WORKING ON IT...");
    }

    public void StartGame()
    {
        if (!gameManager.CanStartGame)
        {
            Debug.LogWarning("No valid player selected.");
            ShowLoginMenu();
            loginMessage.text = "Please select a valid player.";
            return;
        }

        GameSettings settings = new GameSettings();
        string selectedOption = targetsDropdown.options[targetsDropdown.value].text;
        string selectedSize = targetSizeDropdown.options[targetSizeDropdown.value].text;

        if (!int.TryParse(selectedOption, out int maxTargets))
        {
            Debug.LogError("Invalid number of targets");
            return;
        }
        
        float targetSizeMultiplier;

        switch (selectedSize)
        {
            case "Small":
                targetSizeMultiplier = 0.75f;
                break;

            case "Medium":
                targetSizeMultiplier = 1.0f;
                break;

            case "Large":
                targetSizeMultiplier = 1.25f;
                break;

            default:
                targetSizeMultiplier = 1.0f;
                break;
        }

        settings.maxTargets = maxTargets;
        settings.targetSize = targetSizeMultiplier;

        HideAllMenus();
        gameplayHUD.SetActive(true);
        gameplayArea.SetActive(true);

        gameManager.StartGame(settings);
    }

    public void ContinueGame()
    {
        pauseMenu.SetActive(false);
        gameManager.ContinueGame();
    }

    public void CloseGame()
    {
        Debug.Log("Exiting Game");
        Application.Quit();
    }

    public void CancelExit()
    {
        confirmMenu.SetActive(false);
        PauseMenu();
    }

    public void ConfirmExit()
    {
        gameManager.CancelGame();
        gameplayArea.SetActive(false);
        gameplayHUD.SetActive(false);
        ShowMainMenu();
    }

    public void EndGame()
    {
        gameplayHUD.SetActive(false);
        gameplayArea.SetActive(false);
        ShowGameSummary();
    }
}
