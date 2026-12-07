using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;

public class GameSummaryUI : MonoBehaviour
{
    [SerializeField] private GameManager gameManager;

    [SerializeField] private TMP_Text hitsValue;
    [SerializeField] private TMP_Text missesValue;
    [SerializeField] private TMP_Text timeoutsValue;
    [SerializeField] private TMP_Text accuracyValue;
    [SerializeField] private TMP_Text avgReactionValue;
    [SerializeField] private TMP_Text bestReactionValue;

    public void UpdateSummary()
    {
        GameData data = gameManager.GameData;

        hitsValue.text = data.hits.ToString();
        missesValue.text = data.missedClicks.ToString();
        timeoutsValue.text = data.timeouts.ToString();

        accuracyValue.text = data.accuracy.ToString("F1") + " %";
        avgReactionValue.text = data.averageReactionMs.ToString("F0") + " ms";
        bestReactionValue.text = data.bestReactionMs.ToString("F0") + " ms";
    }
}
