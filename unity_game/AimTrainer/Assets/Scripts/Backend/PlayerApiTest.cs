
using System.Collections.Generic;
using UnityEngine;

public class PlayerApiTest : MonoBehaviour
{
    [SerializeField]
    private PlayerApiClient apiClient;

    [SerializeField]
    private bool testPost = false;

    [SerializeField]
    private string testUsername = "Player04";

    private void Start()
    {
        if (testPost)
        {
            StartCoroutine(
                apiClient.CreatePlayer(
                    testUsername,
                    OnPlayerCreated,
                    OnError
                )
            );
        }
        else
        {
            StartCoroutine(
                apiClient.GetPlayers(
                    OnPlayersReceived,
                    OnError
                )
            );
        }
    }

    private void OnPlayerCreated(PlayerResponse player)
    {
        Debug.Log(
            "Player created successfully: " +
            player.Username +
            " | ID: " + player.Id +
            " | Created at: " + player.CreatedAt
        );
    }

    private void OnPlayersReceived(
        List<PlayerResponse> players)
    {
        Debug.Log("Players received: " + players.Count);

        foreach (PlayerResponse player in players)
        {
            Debug.Log(
                "ID: " + player.Id +
                " | Username: " + player.Username +
                " | Created at: " + player.CreatedAt
            );
        }
    }

    private void OnError(long code, string message)
    {
        Debug.LogError(
            "API Error (" + code + "): " + message
        );
    }
}


