using System.Collections;
using System.Collections.Generic;
using System.Data.Common;
using TMPro;
using UnityEngine;
using UnityEngine.Serialization;

public class HUDController : MonoBehaviour
{
    [SerializeField] private GameManager gameManager;

    [SerializeField] private TMP_Text targetText;
    [SerializeField] private TMP_Text hitsText;
    [SerializeField] private TMP_Text missText;
    [SerializeField] private TMP_Text timeoutText;
    [SerializeField] private TMP_Text timeText;

    private void Update()
    {
        if (gameManager == null || !gameManager.InGame)
            return;

        GameData data = gameManager.GameData;

        targetText.text = data.currentTarget.ToString() + "/" + data.totalTargets.ToString();

        hitsText.text = data.hits.ToString();

        missText.text = data.missedClicks.ToString();

        timeoutText.text = data.timeouts.ToString();

        timeText.text = data.elapsedTimeSeconds.ToString("F2");
    }
}
