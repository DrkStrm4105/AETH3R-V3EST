import Constants from "expo-constants";
import { Platform } from "react-native";

/** True when running inside the Expo Go sandbox (full-storage scan unavailable). */
export const IS_EXPO_GO = Constants.appOwnership === "expo";

export const IS_ANDROID = Platform.OS === "android";
export const IS_WEB = Platform.OS === "web";
