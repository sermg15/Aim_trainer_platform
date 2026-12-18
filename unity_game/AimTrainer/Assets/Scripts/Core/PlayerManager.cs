
using System;
using UnityEngine;

public class PlayerManager : MonoBehaviour
{
    [SerializeField] private PlayerApiClient apiClient;

    public PlayerResponse CurrentPlayer { get; private set; }
    public bool HasSelectedPlayer => CurrentPlayer != null;
    public bool IsBusy { get; private set; }

    public void RegisterPlayer(string username, Action<PlayerResponse> onSuccess, Action<string> onError)
    {
        if (IsBusy)
            return;

        username = username.Trim();

        if (!ValidateUsername(username, onError))
            return;

        IsBusy = true;

        StartCoroutine(apiClient.CreatePlayer(
            username,
            player =>
            {
                IsBusy = false;
                onSuccess?.Invoke(player);
            },
            (code, message) =>
            {
                IsBusy = false;
                HandleApiError(code, message, onError);
            }
        ));
    }

    public void SelectPlayer(string username, Action<PlayerResponse> onSuccess, Action<string> onError)
    {
        if (IsBusy)
            return;

        ClearSelectedPlayer();

        username = username.Trim();

        if (!ValidateUsername(username, onError))
            return;

        IsBusy = true;

        StartCoroutine(apiClient.GetPlayers(
            players =>
            {
                IsBusy = false;

                PlayerResponse player = players.Find(p =>
                    p != null &&
                    string.Equals(
                        p.Username,
                        username,
                        StringComparison.OrdinalIgnoreCase
                    )
                );

                if (player == null)
                {
                    onError?.Invoke("Player not found.");
                    return;
                }

                if (!Guid.TryParse(player.Id, out Guid id) ||
                    id == Guid.Empty)
                {
                    onError?.Invoke("Invalid player ID.");
                    return;
                }

                CurrentPlayer = player;
                onSuccess?.Invoke(player);
            },
            (code, message) =>
            {
                IsBusy = false;
                HandleApiError(code, message, onError);
            }
        ));
    }

    public void ClearSelectedPlayer()
    {
        CurrentPlayer = null;
    }

    private bool ValidateUsername(string username, Action<string> onError)
    {
        if (string.IsNullOrWhiteSpace(username))
        {
            onError?.Invoke("Enter a player name.");
            return false;
        }

        if (username.Length < 3 || username.Length > 50)
        {
            onError?.Invoke(
                "Username must contain between 3 and 50 characters."
            );
            return false;
        }

        return true;
    }

    private void HandleApiError(long code, string message, Action<string> onError)
    {
        Debug.LogWarning($"API Error ({code}): {message}");

        switch (code)
        {
            case 0:
                onError?.Invoke("Cannot connect to the server.");
                break;
            case 409:
                onError?.Invoke("Username already exists.");
                break;
            case 422:
                onError?.Invoke("Invalid username.");
                break;
            case 503:
                onError?.Invoke("Database unavailable.");
                break;
            default:
                onError?.Invoke("Unexpected server error.");
                break;
        }
    }
}

