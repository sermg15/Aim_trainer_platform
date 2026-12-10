using Newtonsoft.Json;

public class PlayerResponse
{
    [JsonProperty("id")]
    public string Id { get; set; }

    [JsonProperty("username")]
    public string Username { get; set; }

    [JsonProperty("created_at")]
    public string CreatedAt { get; set; }
}
