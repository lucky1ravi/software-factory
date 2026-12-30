package com.example.product

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

// The colours are also written down in the factory, so change both together.
private val Colours = lightColorScheme(
    primary = Color(0xFF1D4F91),
    background = Color(0xFFF6F7F9),
    onBackground = Color(0xFF17202E),
    error = Color(0xFFA32020),
)

@Composable
fun AppTheme(content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = Colours, content = content)
}
