using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;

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

    // Reference to HID gameplay 
    [SerializeField] private GameObject gameplayHUD;

    [SerializeField] private GameManager gameManager;
    [SerializeField] private TMP_Dropdown targetsDropdown;
    [SerializeField] private GameObject helpMenu;
    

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
        HideAllMenus();
        mainMenu.SetActive(true);
    }

    public void ShowLoginMenu()
    {
        HideAllMenus();
        loginMenu.SetActive(true);
    }

    public void ShowRegisterMenu()
    {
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
        gameplayHUD.SetActive(false);
        HideAllMenus();
        gameSummaryMenu.SetActive(true);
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
        Debug.Log("Creating New Player");
        Debug.Log("WORKING ON IT...");
    }

    public void LoginPlayer()
    {
        Debug.Log("Logging In Player");
        Debug.Log("WORKING ON IT...");
    }

    public void ShowAnalysis()
    {
        Debug.Log("Showing Analysis inside Web");
        Debug.Log("WORKING ON IT...");
    }

    public void StartGame()
    {
        GameSettings settings = new GameSettings();
        string selectedOption = targetsDropdown.options[targetsDropdown.value].text;

        if (!int.TryParse(selectedOption, out int maxTargets))
        {
            Debug.LogError("Invalid number of targets");
            return;
        }

        settings.maxTargets = maxTargets;

        HideAllMenus();
        gameplayHUD.SetActive(true);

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

    public void CancelCurrentGame()
    {
        gameManager.CancelGame();

        gameplayHUD.SetActive(false);
        ShowMainMenu();
    }
}
