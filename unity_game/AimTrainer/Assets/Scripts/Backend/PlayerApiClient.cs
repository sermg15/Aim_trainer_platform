using System;
using System.Collections;
using System.Collections.Generic;
using System.Text;
using Newtonsoft.Json;
using UnityEngine;
using UnityEngine.Networking;

public class PlayerApiClient : MonoBehaviour
{
    [SerializeField] private string baseUrl = "http://127.0.0.1:8000";
    [SerializeField] private int timeoutSeconds = 10;

    public IEnumerator GetPlayers(Action<List<PlayerResponse>> onSuccess, Action<long, string> onError)
    {
        string url = baseUrl.TrimEnd('/') + "/players";

        using (UnityWebRequest request = UnityWebRequest.Get(url))
        {
            request.timeout = timeoutSeconds;

            yield return request.SendWebRequest();

            if (request.result != UnityWebRequest.Result.Success)
            {
                onError?.Invoke(
                    request.responseCode,
                    request.error
                );

                yield break;
            }

            List<PlayerResponse> players;

            try
            {
                players = JsonConvert.DeserializeObject<List<PlayerResponse>>(
                    request.downloadHandler.text
                );

                if (players == null)
                    throw new JsonSerializationException("Invalid player list");
            }
            catch (JsonException exception)
            {
                onError?.Invoke(
                    request.responseCode,
                    "Invalid JSON: " + exception.Message
                );

                yield break;
            }

            onSuccess?.Invoke(players);
        }
    }


    public IEnumerator CreatePlayer(string username, Action<PlayerResponse> onSuccess, Action<long, string> onError)
    {
        string url = baseUrl.TrimEnd('/') + "/players";

        PlayerCreateRequest playerRequest = new PlayerCreateRequest(username);

        string json = JsonConvert.SerializeObject(playerRequest);
        byte[] body = Encoding.UTF8.GetBytes(json);  // Convert JSON string to byte array

        using (UnityWebRequest request = new UnityWebRequest(url, "POST"))
        {
            request.uploadHandler = new UploadHandlerRaw(body);
            request.downloadHandler = new DownloadHandlerBuffer();
            request.SetRequestHeader("Content-Type", "application/json");
            request.timeout = timeoutSeconds;

            yield return request.SendWebRequest();

            if (request.result != UnityWebRequest.Result.Success)
            {
                onError?.Invoke(
                    request.responseCode,
                    request.error
                );

                yield break;
            }

            PlayerResponse player;

            try
            {
                player = JsonConvert.DeserializeObject<PlayerResponse>(request.downloadHandler.text);

                if (player == null || string.IsNullOrEmpty(player.Id))
                    throw new JsonSerializationException("Invalid player response");
            }
            catch (JsonException exception)
            {
                onError?.Invoke(
                    request.responseCode,
                    "Invalid JSON: " + exception.Message
                );

                yield break;
            }

            onSuccess?.Invoke(player);
        }
    }

}

