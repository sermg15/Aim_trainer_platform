using Newtonsoft.Json;

public class PlayerCreateRequest
{
    [JsonProperty("username")]
    public string Username { get; set; }

    public PlayerCreateRequest(string username)
    {
        Username = username;
    }
}
